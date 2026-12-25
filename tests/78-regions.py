#!/usr/bin/python3
# -----------------------------------------------------------------------------
#  The Python binding for Cyberiada GraphML library
#
#  Several regions of a state, the do activity, the PNST 984 constraints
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
import CyberiadaML


def refused(call, *args):
    try:
        call(*args)
    except CyberiadaML.ParametersException:
        return True
    return False


try:
    d = CyberiadaML.LocalDocument()
    d.open(sys.argv[0] + "-input.graphml", CyberiadaML.formatCyberiada10,
           CyberiadaML.geometryFormatNone, False, False, False, False, False, True)
    state = d.find_element_by_id("p0")
    assert isinstance(state, CyberiadaML.State)
    assert state.has_regions()
    regions = state.get_regions()
    assert [r.get_id() for r in regions] == ["p0-0:", "p0-1:"]
    assert all(isinstance(r, CyberiadaML.Region) for r in regions)
    assert all(e.get_type() == CyberiadaML.elementRegion for e in state.get_children())
    assert [s.get_name() for s in state.get_substates()] == ["Left", "Right"]
    assert d.find_element_by_id("r2s").get_parent().get_id() == "p0-1:"
    assert not d.check_sm()

    # the only region of a state gets an element with the second one
    d = CyberiadaML.Document()
    sm = d.new_state_machine("SM")
    initial = d.new_initial(sm)
    choice = d.new_choice(sm)
    state = d.new_state(sm, "S", CyberiadaML.Action(CyberiadaML.actionDo, "spin()"))
    d.new_state(state, "A")
    assert not state.has_regions() and len(state.get_regions()) == 0
    second = d.new_region(state)
    assert state.has_regions() and len(state.get_regions()) == 2
    d.new_state(second, "B")
    assert refused(d.new_state, state, "C")
    assert refused(d.new_region, None)
    d.new_region(state, "third", CyberiadaML.Rect(0, 0, 10, 10))
    assert state.get_regions()[2].get_geometry_rect().width == 10

    # a transition from a pseudostate has no event
    d.new_transition(sm, CyberiadaML.transitionExternal, initial, choice, CyberiadaML.Action())
    t = d.new_transition(sm, CyberiadaML.transitionExternal, choice, state,
                         CyberiadaML.Action("EVENT", "else"))
    findings = d.check_sm()
    assert [(f.clause, f.element) for f in findings] == [("7.6.5", t.get_id())]
    assert findings[0].message

    # written and read again
    text = d.encode()
    again = CyberiadaML.Document()
    again.decode(text)
    copy = again.find_element_by_id(state.get_id())
    assert len(copy.get_regions()) == 3
    action = copy.get_actions()[0]
    assert action.get_type() == CyberiadaML.actionDo
    assert action.get_behavior() == "spin()"
except Exception:
    traceback.print_exc()
    exit(1)
exit(0)
