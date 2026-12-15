#!/usr/bin/python3
# -----------------------------------------------------------------------------
#  The Python binding for Cyberiada GraphML library
#
#  The EXT-ARCH documents: the model, the records, the check, the factory
# 
#  Copyright (C) 2026 Alexey Fedoseev <aleksey@fedoseev.net>
# 
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation, either version 3 of the License, or
#  (at your option) any later version.
# 
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
# 
#  You should have received a copy of the GNU General Public License
#  along with this program. If not, see https://www.gnu.org/licenses/
#  ----------------------------------------------------------------------------- 

import sys
import traceback
import CyberiadaML as cy


def open_document(path, strict, architecture):
    d = cy.LocalDocument()
    d.open(path, cy.formatCyberiada10, cy.geometryFormatCyberiada10,
           False, False, False, False, False, strict, architecture)
    return d


def find_diff(diff, element_id):
    for machine in diff.machines:
        for element in machine.elements:
            if element.second == element_id:
                return element
    return None


def throws(call):
    try:
        call()
    except cy.Exception:
        return True
    return False


try:
    prefix = sys.argv[0] + "-"
    geometry = cy.DiffOptions(geometry=True)

    # a program reading state machines never takes an architecture for one
    try:
        open_document(prefix + "links.graphml", False, False)
        exit(1)
    except cy.CybMLException as e:
        assert "architecture" in str(e)

    # the model of an architecture
    links = open_document(prefix + "links.graphml", True, True)
    assert links.is_architecture()
    assert not links.get_state_machines()
    assert links.get_file_format_str() == "Cyberiada-GraphML-Architecture-1.0"
    assert not links.get_meta().standard_version
    assert links.get_meta().get_string("platform") == "ArduinoUno"
    assert links.get_name() == "Links"
    arch = links.get_architecture()
    assert isinstance(arch, cy.Architecture) and arch.get_id() == "G"
    assert links.get_meta_element().get_parent().get_id() == "G"
    level = links.find_element_by_id("lScenario")
    assert isinstance(level, cy.Level) and level.get_type() == cy.elementLevel
    assert level.get_level_kind() == "scenario" and level.get_time() == "10 ms"
    uno = links.find_element_by_id("uno")
    assert uno.get_type() == cy.elementArchElement and uno.get_parent().get_id() == "lScenario"
    assert uno.get_element_type() == "arduino-uno-r3" and uno.get_run() == "main.graphml"
    assert not uno.get_title()
    ports = uno.get_ports()
    assert len(ports) == 3 and ports[2].get_name() == "USB"
    assert isinstance(ports[2], cy.Port)
    robot = links.find_element_by_id("robot")
    assert robot.get_title() == "Robot computer"
    records = robot.get_records()
    assert len(records) == 4 and records[2].name == "colour"
    assert links.find_element_by_id("j1").get_type() == cy.elementJunction
    assert len(arch.get_connections()) == 4
    assert [e.get_name() for e in arch.find_elements_by_type(cy.elementArchElement)] == ["uno", "robot", "ok"]
    d1 = links.find_element_by_id("d1")
    assert isinstance(d1, cy.Connection)
    assert d1.get_label() == "CSV" and d1.get_source_element_id() == "uno:USB"
    assert d1.has_geometry_polyline() and d1.has_geometry_label_point()
    note = links.find_element_by_id("cNote")
    assert len(note.get_subjects()) == 5 and note.get_subjects()[3].get_element().get_id() == "d1"
    assert not links.check_arch()
    print(links)

    # written in its dialect and read back strictly, the same document
    buffer = links.encode()
    assert "Cyberiada-GraphML-Architecture-1.0" in buffer
    assert "standardVersion" not in buffer
    back = cy.Document()
    back.decode(buffer, cy.formatCyberiada10, cy.geometryFormatCyberiada10, strict=True, architecture=True)
    assert not links.diff(back, geometry).changed()
    assert throws(lambda: links.encode(cy.formatLapki))
    assert throws(lambda: links.encode(cy.formatLegacyYED))

    # the coordinates of the editor and back
    copy = cy.LocalDocument(links)
    assert not links.diff(copy, geometry).changed()
    copy.convert_geometry(cy.geometryFormatQt)
    copy.convert_geometry(cy.geometryFormatCyberiada10)
    assert not links.diff(copy, geometry).changed()

    # the records: in place or appended, a change is a RECORDS difference
    edited = copy.find_element_by_id("robot")
    edited.set_record("colour", "blue")
    edited.set_record("weight", "2 kg")
    records = edited.get_records()
    assert records[2].value == "blue" and records[4].name == "weight"
    assert edited.has_record("weight") and edited.get_record("weight") == "2 kg"
    edited.remove_record("weight")
    assert throws(lambda: edited.remove_record("weight"))
    assert throws(lambda: edited.get_record("weight"))
    assert throws(lambda: edited.set_record("", "x"))
    records = edited.get_records()
    records.append(cy.Record("weight", "3 kg"))
    edited.set_records(records)
    assert edited.get_record("weight") == "3 kg"
    edited.remove_record("weight")
    copy.find_element_by_id("d1").set_record("label", "JSON")
    diff = links.diff(copy)
    robot_diff = find_diff(diff, "robot")
    d1_diff = find_diff(diff, "d1")
    assert robot_diff.kind == cy.diffKindNode and robot_diff.flags == cy.diffRecords
    assert d1_diff.kind == cy.diffKindConnection and d1_diff.flags == cy.diffRecords
    assert find_diff(diff, "uno").flags == 0

    # no layout of an architecture yet
    assert throws(lambda: copy.reconstruct_geometry(False))

    # a draft: refused by the strict mode, listed by the check
    try:
        open_document(prefix + "port-in-root.graphml", True, True)
        exit(1)
    except cy.ArchException:
        pass
    draft = open_document(prefix + "port-in-root.graphml", False, True)
    findings = draft.check_arch()
    assert len(findings) == 1
    assert findings[0].requirement == "CGML-ARCH-5.1-1" and findings[0].rule == "ARCH-5"
    assert findings[0].element and findings[0].message

    # the option leaves a state machine as it is
    machine = open_document(prefix + "machine.graphml", True, True)
    assert not machine.is_architecture() and machine.get_architecture() is None
    assert len(machine.get_state_machines()) == 1 and not machine.check_arch()

    # the factory
    built = cy.LocalDocument()
    assert throws(lambda: built.reset_architecture("", "ArduinoUno"))
    built.reset_architecture("Systems", "")
    assert built.is_architecture() and not built.meta().get_string("platform") and not built.check_arch()
    built.reset_architecture("Built", "ArduinoUno")
    root = built.get_architecture()
    assert root is not None and built.is_architecture()
    assert throws(lambda: built.new_state_machine("SM"))
    board = built.new_arch_element(root, "uno", "arduino-uno-r3", cy.Rect(20, 40, 200, 120))
    board.set_record("run", "main.graphml")
    d2 = built.new_port(board, "D2", cy.Point(60, -60))
    assert d2.get_id() == "uno:D2"
    assert throws(lambda: built.new_port(board, "D2"))
    scenario = built.new_level(root, "Scenario", "scenario", cy.Rect(300, 0, 200, 160))
    scenario.set_record("time", "10 ms")
    ok = built.new_arch_element(scenario, "ok", "button", cy.Rect(20, 40, 70, 40))
    ok1 = built.new_port(ok, "1", cy.Point(35, 0))
    assert throws(lambda: built.new_arch_element(ok, "bad", "button"))
    j = built.new_junction(root, cy.Point(250, 20))
    assert throws(lambda: built.new_connection(root, ok, d2))
    built.new_connection(root, ok1, j)
    wire = built.new_connection(root, j, d2)
    wire.set_record("label", "wire")
    comment = built.new_comment(root, "The button starts the game.", cy.Rect(20, 200, 160, 40))
    built.add_comment_to_element(comment, wire)
    built.add_comment_to_element(comment, scenario)
    assert not built.check_arch()
    built.save_as(sys.argv[0] + ".graphml", cy.formatCyberiada10)
    reread = open_document(sys.argv[0] + ".graphml", True, True)
    assert reread.get_name() == "Built" and not reread.check_arch()
except Exception:
    traceback.print_exc()
    exit(1)
exit(0)
