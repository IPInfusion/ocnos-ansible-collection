#!/usr/bin/python
# -*- coding: utf-8 -*-
#
# Copyright (C) 2020 IP Infusion.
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
# Module to configure OcNOS installed Switches.
# IP Infusion
#
from __future__ import absolute_import, division, print_function
__metaclass__ = type


ANSIBLE_METADATA = {'metadata_version': '1.1',
                    'status': ['preview'],
                    'supported_by': 'community'}


DOCUMENTATION = """
---
module: ocnos_config
version_added: "2.9"
author: "IP Infusion OcNOS Ansible Development Team"
short_description: Manage IP Infusion OcNOS configuration sections
description:
  - IP Infusion OcNOS configurations use a simple block indent file syntax
    for segmenting configuration into sections.  This module provides
    an implementation for working with OcNOS configuration sections in
    a deterministic way.
extends_documentation_fragment: ipinfusion.ocnos.ocnos
notes:
  - Tested against OcNOS 1.3.8
options:
  lines:
    description:
      - The ordered set of commands that should be configured in the
        section.  The commands must be the exact same commands as found
        in the device running-config.  Be sure to note the configuration
        command syntax as some commands are automatically modified by the
        device config parser.
    type: list
    aliases: ['commands']
  parents:
    description:
      - The ordered set of parents that uniquely identify the section
        the commands should be checked against.  If the parents argument
        is omitted, the commands are checked against the set of top
        level or global commands.
    type: list
  src:
    description:
      - Specifies the source path to the file that contains the configuration
        or configuration template to load.  The path to the source file can
        either be the full path on the Ansible control host or a relative
        path from the playbook or role root directory.  This argument is
        mutually exclusive with I(lines), I(parents).
      - The file is processed as a Jinja2 template.  C(template) is the
        preferred name, C(src) keeps working.
    type: path
    aliases: ['template']
  before:
    description:
      - The ordered set of commands to push on to the command stack if
        a change needs to be made.  This allows the playbook designer
        the opportunity to perform configuration commands prior to pushing
        any changes without affecting how the set of commands are matched
        against the system.
    type: list
  after:
    description:
      - The ordered set of commands to append to the end of the command
        stack if a change needs to be made.  Just like with I(before) this
        allows the playbook designer to append a set of commands to be
        executed after the command set.
    type: list
  match:
    description:
      - Instructs the module on the way to perform the matching of
        the set of commands against the current device config.  If
        match is set to I(line), commands are matched line by line.  If
        match is set to I(strict), command lines are matched with respect
        to position.  If match is set to I(exact), command lines
        must be an equal match.  Finally, if match is set to I(none), the
        module will not attempt to compare the source configuration with
        the running configuration on the remote device.
    type: str
    default: line
    choices: ['line', 'strict', 'exact', 'none']
  replace:
    description:
      - Instructs the module on the way to perform the configuration
        on the device.  If the replace argument is set to I(line) then
        the modified lines are pushed to the device in configuration
        mode.  If the replace argument is set to I(block) then the entire
        command block is pushed to the device in configuration mode if any
        line is not correct.
    type: str
    default: line
    choices: ['line', 'block', 'config']
  save_when:
    description:
      - When changes are made to the device running-configuration, the
        changes are not copied to non-volatile storage by default.  Using
        this argument will change that before.  If the argument is set to
        I(always), then the running-config will always be copied to the
        startup-config and the I(modified) flag will always be set to
        True.  If the argument is set to I(modified), then the running-config
        will only be copied to the startup-config if it has changed since
        the last save to startup-config.  If the argument is set to
        I(never), the running-config will never be copied to the
        startup-config.  If the argument is set to I(changed), then the running-config
        will only be copied to the startup-config if the task has made a change.
    type: str
    default: never
    choices: ['always', 'never', 'modified', 'changed']
  backup:
    description:
      - This argument will cause the module to create a full backup of
        the current C(running-config) from the remote device before any
        changes are made. If the C(backup_options) value is not given,
        the backup file is written to the C(backup) folder in the playbook
        root directory. If the directory does not exist, it is created.
    type: bool
    default: 'no'
  running_config:
    description:
      - The module, by default, will connect to the remote device and
        retrieve the current running-config to use as a base for comparing
        against the contents of source. There are times when it is not
        desirable to have the task get the current running-config for
        every task in a playbook.  The I(running_config) argument allows the
        implementer to pass in the configuration to use as the base
        config for comparison.
    aliases: ['config']
    type: str
  diff_ignore_lines:
    description:
      - Use this argument to specify one or more lines that should be
        ignored during the diff.  This is used for lines in the configuration
        that are automatically updated by the system.  This argument takes
        a list of regular expressions or exact line matches.
    type: list
  backup_options:
    description:
      - This is a dict object containing configurable options related to backup file path.
        The value of this option is read only when C(backup) is set to I(yes), if C(backup) is set
        to I(no) this option will be silently ignored.
    suboptions:
      filename:
        description:
          - The filename to be used to store the backup configuration. If the the filename
            is not given it will be generated based on the hostname, current time and date
            in format defined by <hostname>_config.<current-date>@<current-time>
        type: str
      dir_path:
        description:
          - This option provides the path ending with directory name in which the backup
            configuration file will be stored. If the directory does not exist it will be first
            created and the filename is either the value of C(filename) or default filename
            as described in C(filename) options description. If the path value is not given
            in that case a I(backup) directory will be created in the current working directory
            and backup configuration will be copied in C(filename) within I(backup) directory.
        type: path
    type: dict
"""

EXAMPLES = """
- name: configure top level configuration
  ipinfusion.ocnos.ocnos_config:
    lines: "hostname {{ inventory_hostname }}"

- name: configure interface settings
  ipinfusion.ocnos.ocnos_config:
    lines:
      - description test interface set by ansible
      - ip address 172.16.100.1/24
    parents: interface eth2

- name: load a config from disk and replace the current config
  ipinfusion.ocnos.ocnos_config:
    src: config.cfg
    backup: yes

- name: configure from a Jinja2 template
  ipinfusion.ocnos.ocnos_config:
    template: templates/users.j2

- name: configurable backup path
  ipinfusion.ocnos.ocnos_config:
    src: config.cfg
    backup: yes
    backup_options:
      filename: backup.cfg
      dir_path: /home/user
"""

RETURN = """
updates:
  description: The set of commands that will be pushed to the remote device
  returned: Only when lines is specified.
  type: list
  sample: ['...', '...']
backup_path:
  description: The full path to the backup file
  returned: when backup is yes
  type: str
  sample: /playbooks/ansible/backup/ocnos01.2019-07-16@22:28:34
"""
import os
import re
from ansible.module_utils.basic import AnsibleModule
from ansible_collections.ipinfusion.ocnos.plugins.module_utils.ocnos import run_commands, load_config, get_config
from ansible_collections.ipinfusion.ocnos.plugins.module_utils.ocnos import ocnos_argument_spec, check_args
from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.config import NetworkConfig, dumps

def get_running_config(module):
    contents = module.params['running_config']
    if not contents:
        contents = get_config(module)
    return NetworkConfig(indent=1, contents=contents)


def save_config(module, result):
    result['changed'] = True
    if not module.check_mode:
        run_commands(module, 'copy running-config startup-config\r')
    else:
        module.warn('Skipping command `copy running-config startup-config` '
                    'due to check_mode.  Configuration not copied to '
                    'non-volatile storage')


def get_candidate(module):
    candidate = NetworkConfig(indent=1)
    if module.params['src']:
        if os.path.isfile(module.params['src']):
            candidate.loadfp(module.params['src'])
        else:
            candidate.load(module.params['src'])
    elif module.params['lines']:
        parents = module.params['parents'] or list()
        candidate.add(module.params['lines'], parents=parents)
    return candidate


# Commands of which only one can exist, so a new value replaces the old line
SINGLE_VALUE = re.compile(r'(description|mtu|hostname|router-id|neighbor \S+ description) ')


def preview_diff(running, candidate, updates):
    """Return one diff per changed section (interface, router, ...), for --diff.

    Every section is shown completely. Commands in configure mode are shown
    without surrounding lines. The result is a preview, made without asking the
    device: a `no <line>` that matches nothing is shown as an added line, and only
    the SINGLE_VALUE commands are known to replace an existing line.
    """
    original = [(tuple(item.parents) + (item.text,), item.raw.rstrip()) for item in running.items]
    lines = list(original)
    wanted = [tuple(item.parents) + (item.text,) for item in candidate.items]
    sections = []
    removed, added = [], []

    def end_of(path):
        """Index after `path` and everything below it, None if it is not there"""
        found = [i for i, line in enumerate(lines) if line[0][:len(path)] == path]
        return found[-1] + 1 if found else None

    def record(path, raw, target, is_section):
        if len(path) > 1 or is_section:
            if path[0] not in sections:
                sections.append(path[0])
        else:
            target.append(raw)

    def remove(path):
        gone = [line for line in lines if line[0][:len(path)] == path]
        if gone:
            record(path, gone[0][1], removed, len(gone) > 1)
            lines[:] = [line for line in lines if line not in gone]
        return bool(gone)

    for item in updates:
        parents = tuple(item.parents)
        path = parents + (item.text,)
        if any(known == path for known, raw in lines):
            continue  # an existing parent, sent to enter its section

        if item.text.startswith('no ') and remove(parents + (item.text[3:],)):
            continue

        position = None
        single = SINGLE_VALUE.match(item.text)
        if single:
            for i, (known, raw) in enumerate(lines):
                if known[:-1] == parents and known[-1].startswith(single.group(0)):
                    remove(known)
                    position = i
                    break

        if position is None and path in wanted:
            # Put it after the line that precedes it in the wanted configuration
            for previous in reversed(wanted[:wanted.index(path)]):
                if previous[:-1] == parents:
                    position = end_of(previous)
                    if position is not None:
                        break
        if position is None and parents:
            position = end_of(parents)
        if position is None:
            position = len(lines)
            if lines and lines[-1][0] == ('end',):
                position -= 1

        raw = ' ' * len(parents) + item.text
        record(path, raw, added, item.has_children)
        lines.insert(position, (path, raw))

    def section_diff(name, before, after):
        return dict(before=''.join(line + '\n' for line in before),
                    after=''.join(line + '\n' for line in after),
                    before_header=name, after_header=name)

    diffs = [section_diff('configure', removed, added)] if removed or added else []
    for name in sections:
        diffs.append(section_diff(name,
                                  [raw for path, raw in original if path[0] == name],
                                  [raw for path, raw in lines if path[0] == name]))
    return diffs


def run(module, result):
    match = module.params['match']
    replace = module.params['replace']
    replace_config = replace == 'config'
    diff_ignore_lines = module.params['diff_ignore_lines']
    path = module.params['parents']
    check_mode = module.check_mode

    candidate = get_candidate(module)
    if match != 'none' and replace != 'config':
        contents = get_running_config(module)
        configobj = NetworkConfig(contents=contents, indent=1)
        commands = candidate.difference(configobj, path=path, match=match,
                                        replace=replace)
    else:
        commands = candidate.items

    if commands:
        preview = preview_diff(get_running_config(module), candidate, commands) if module._diff else None
        commands = dumps(commands, 'commands').split('\n')

        if any((module.params['lines'], module.params['src'])):
            if module.params['before']:
                commands[:0] = module.params['before']

            if module.params['after']:
                commands.extend(module.params['after'])

            result['commands'] = commands

        if check_mode:
            diff = list(commands)
        else:
            diff = load_config(module, commands, commit=module.params['commit'])
            for response in diff or []:
                # The cliconf plugin carries on after these, the line may not be applied
                if response.startswith('IGNORED'):
                    module.warn('The switch refused a command, continued anyway: %s'
                                % ' '.join(response[len('IGNORED'):].split()))
        if diff_ignore_lines:
            final_diff =[]
            for each_line in diff:
                final_diff.append(each_line)
            debug=[]
            for each_ignore_line in diff_ignore_lines.split("|"):
              check_for_diff = 1
              debug.append(diff)
              for each_diff_line in final_diff:
                 if each_diff_line in diff:
                   if re.search(each_ignore_line, each_diff_line):
                      check_for_diff = 0
                   debug.append(each_diff_line)
                   if str(each_ignore_line) in str(each_diff_line):
                      check_for_diff = 0
                   elif each_diff_line.find(each_ignore_line) != -1:
                      check_for_diff = 0
                   if check_for_diff == 0:
                     diff.remove(each_diff_line)
                     check_for_diff = 1

            result['diff'] = preview or dict(prepared='\n'.join(diff) + '\n')
            result['changed'] = True
        else:
            result['diff'] = preview or dict(prepared='\n'.join(diff) + '\n')
            result['changed'] = True

    running_config = module.params['running_config']
    startup_config = None

    if module.params['save_when'] == 'always':
        save_config(module, result)
    elif module.params['save_when'] == 'modified':
        output = run_commands(module, ['show running-config', 'show startup-config'])

        running_config = NetworkConfig(indent=1, contents=output[0], ignore_lines=diff_ignore_lines)
        startup_config = NetworkConfig(indent=1, contents=output[1], ignore_lines=diff_ignore_lines)

        if running_config.sha1 != startup_config.sha1:
            save_config(module, result)
    elif module.params['save_when'] == 'changed' and result['changed']:
        save_config(module, result)


def main():
    """main entry point for module execution
    """
    backup_spec = dict(
        filename=dict(),
        dir_path=dict(type='path')
    )
    argument_spec = dict(
        src=dict(type='path', aliases=['template']),
        commit=dict(type='bool', default=True),

        lines=dict(aliases=['commands'], type='list'),
        parents=dict(type='list'),

        before=dict(type='list'),
        after=dict(type='list'),

        match=dict(default='line', choices=['line', 'strict', 'exact', 'none']),
        replace=dict(default='line', choices=['line', 'block', 'config']),

        running_config=dict(aliases=['config']),
        backup=dict(type='bool', default=False),
        backup_options=dict(type='dict', options=backup_spec),
        save_when=dict(choices=['always', 'never', 'modified', 'changed'], default='never'),
        diff_ignore_lines=dict(type='str',default=""),
    )

    argument_spec.update(ocnos_argument_spec)

    mutually_exclusive = [('lines', 'src'),
                          ('parents', 'src')]

    required_if = [('match', 'strict', ['lines']),
                   ('match', 'exact', ['lines']),
                   ('replace', 'block', ['lines']),
                   ('replace', 'config', ['src'])]

    module = AnsibleModule(argument_spec=argument_spec,
                           mutually_exclusive=mutually_exclusive,
                           required_if=required_if,
                           supports_check_mode=True)

    warnings = list()
    check_args(module, warnings)

    result = dict(changed=False, warnings=warnings)

    if module.params['backup']:
        result['__backup__'] = get_config(module)

    run(module, result)
    module.exit_json(**result)


if __name__ == '__main__':
    main()
