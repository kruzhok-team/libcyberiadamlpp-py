# The Python 3 binding for the Cyberida State Machine Library

The Python 3 binding for the [C++ library for processing
CyberiadaML](https://github.com/kruzhok-team/libcyberiadamlpp/) - the
version of GraphML for storing state machine graphs used by the
Cyberiada Project, the Berloga Project games and the Orbita Simulator.

This is the Python 3 interface for the libcyberiadamlpp C++ library.

The code is distributed under the Lesser GNU Public License (version 3), the documentation -- under
the GNU Free Documentation License (version 1.3).

## Requirements

* libcyberiadamlpp (version 1.1+, with libcyberiadaml 1.1+ and libhtreegeom 1.3+)
* cmake (version 3.21+)
* pybind11
* python3 (version 3.8+)

## Installation

Building on Windows is described in the
[libcyberiadaml](https://github.com/kruzhok-team/libcyberiadaml) documentation:
`docs/BUILD-WINDOWS.md`.

Create `build` directory: `mkdir build && cd build`

Run `cmake ..` to build the library binaries and the test program.

Run `make install` to install the library.

Run `cpack -G DEB` to build the Debian package: `python3-libcyberiadamlpp`
with the Python module.

Use CMake parameters to change the build type / installation prefix / etc.

## Regions and checks

A state with one region holds its children itself, a state with several regions holds the
`Region` elements only (libcyberiadamlpp `docs/API.md`, Regions). `check_sm` gives the broken
constraints of ПНСТ 984, which no reader refuses.

```python
second = doc.new_region(state)          # the children of the state move into the first region
doc.new_state(second, "Blink")          # a state with regions takes the elements in a region
for region in state.get_regions():
    print(region.get_id(), [e.get_id() for e in region.get_children()])
for finding in doc.check_sm():
    print(finding.clause, finding.element, finding.message)
```

## Architecture documents

The architecture documents of the dialect `Cyberiada-GraphML-Architecture-1.0` are bound as
the libcyberiadamlpp classes (its `docs/API.md`): `Architecture`, `ArchElement`, `Port`,
`Junction`, `Level`, `Connection`, the `Record` list (a copy: `set_records` writes it back),
`ArchFinding` and `ArchException`. The factory is `reset_architecture`, `new_arch_element`,
`new_port`, `new_junction`, `new_level` and `new_connection` of the document.

```python
import CyberiadaML as cy

doc = cy.LocalDocument()
doc.open("instrument-arch.graphml", architecture=True)   # without it: FormatException
if doc.is_architecture():
    arch = doc.get_architecture()
    for e in arch.find_elements_by_type(cy.elementArchElement):
        print(e.get_name(), e.get_element_type(), [(r.name, r.value) for r in e.get_records()])
for finding in doc.check_arch():
    print(finding.requirement, finding.rule, finding.element, finding.message)
```

The keyword `architecture` comes after `strict` in `open` and `decode`; a program reading state
machines leaves it out and an architecture is refused.

## Testing

The tests are run by CTest. From the `build` directory:

`cmake .. && make && ctest`

Use `ctest -R <regexp>` to filter the tests.

The wrapper script builds the library and runs the tests in one step
(from the `build` directory): `run-tests.sh`. The optional argument of
the script is a regular expression to filter the tests.

If the libcyberiadaml / libcyberiadamlpp libraries are installed into a
non-standard prefix, set `LD_LIBRARY_PATH` accordingly before running
`cmake` - the test environment captures it at configure time.
