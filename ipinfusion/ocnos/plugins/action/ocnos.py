# Copyright (C) 2019 IP Infusion
#
# GNU General Public License v3.0+
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
#
# Contains Action Plugin methods for OcNOS Config Module
# IP Infusion
#

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import os
import sys
import copy

from ansible import constants as C
from ansible.errors import AnsibleError
from ansible_collections.ansible.netcommon.plugins.action.network import ActionModule as ActionNetworkModule
from ansible_collections.ipinfusion.ocnos.plugins.module_utils.ocnos import ocnos_provider_spec
from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.utils import load_provider
from ansible.module_utils.connection import Connection
from ansible.module_utils._text import to_text
from ansible.utils.display import Display

try:
    from ansible.template import trust_as_template  # ansible-core 2.19+
except ImportError:
    def trust_as_template(value):
        return value

display = Display()


class ActionModule(ActionNetworkModule):

    def run(self, tmp=None, task_vars=None):
        del tmp  # tmp no longer has any effect

        self._config_module = True if '_config' in self._task.action else False
        if self._config_module and 'template' in self._task.args:
            if 'src' in self._task.args:
                return {'failed': True, 'msg': "parameters are mutually exclusive: src|template"}
            self._task.args['src'] = self._task.args.pop('template')

        socket_path = None
        if self._play_context.connection == 'local':
            provider = load_provider(ocnos_provider_spec, self._task.args)
            pc = copy.deepcopy(self._play_context)
            pc.connection = 'network_cli'
            pc.network_os = 'ocnos'
            pc.remote_addr = provider['host'] or self._play_context.remote_addr
            pc.port = provider['port'] or self._play_context.port or 22
            pc.remote_user = provider['username'] or self._play_context.connection_user
            pc.password = provider['password'] or self._play_context.password
            pc.private_key_file = provider['ssh_keyfile'] or self._play_context.private_key_file
            command_timeout = int(provider['timeout'] or C.PERSISTENT_COMMAND_TIMEOUT)
            pc.become = provider['authorize'] or True
            pc.become_pass = provider['auth_pass']
            pc.become_method = 'enable'

            display.vvv('using connection plugin %s (was local)' % pc.connection, pc.remote_addr)
            connection = self._shared_loader_obj.connection_loader.get('persistent', pc, sys.stdin, task_uuid=self._task._uuid)
            connection.set_options(direct={'persistent_command_timeout': command_timeout})

            socket_path = connection.run()
            display.vvvv('socket_path: %s' % socket_path, pc.remote_addr)
            if not socket_path:
                return {'failed': True,
                        'msg': 'unable to open shell. Please see: ' +
                               'https://docs.ansible.com/ansible/network_debug_troubleshooting.html#unable-to-open-shell'}

            task_vars['ansible_socket'] = socket_path

        # make sure we are in the right cli context which should be
        # enable mode and not config module or exec mode
        if socket_path is None:
            socket_path = self._connection.socket_path

        conn = Connection(socket_path)
        out = conn.get_prompt()
        prompt = to_text(out, errors='surrogate_then_replace').strip()
        if prompt.endswith(')#'):
            display.vvvv('In Config mode, sending exit to device', self._play_context.remote_addr)
            conn.send_command('exit')
        elif not prompt.endswith('#'):
            conn.send_command('enable')

        result = super(ActionModule, self).run(task_vars=task_vars)
        return result

    def _handle_src_option(self, convert_data=True):
        """Template `src` (alias `template`) here: netcommon deprecated doing this for us and removes it after 2028-01-01"""
        src = self._task.args.get('src')
        working_path = self._get_working_path()

        if os.path.isabs(src):
            source = src
        else:
            source = (self._loader.path_dwim_relative(working_path, 'templates', src)
                      or self._loader.path_dwim_relative(working_path, src))

        if not source or not os.path.exists(source):
            raise AnsibleError('path specified in src not found')

        try:
            with open(source, 'rb') as f:
                template_data = to_text(f.read(), errors='surrogate_or_strict')
        except (IOError, OSError) as e:
            raise AnsibleError('unable to load src file %s: %s' % (source, to_text(e)))

        searchpath = [working_path]
        if self._task._role is not None:
            searchpath.append(self._task._role._role_path)
            searchpath.extend(role._role_path for role in self._task._block.get_dep_chain() or [])
        searchpath.append(os.path.dirname(source))
        self._templar.environment.loader.searchpath = searchpath

        self._task.args['src'] = self._templar.template(trust_as_template(template_data))
