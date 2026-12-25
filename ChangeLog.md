# libcyberiadamlpp-py project changelog

## Version 1.3.0

Added:
- several regions of a state (libcyberiadamlpp 1.3.0): `Region`, `elementRegion`,
  `State.has_regions`, `State.get_regions`, `new_region`; the do activity `actionDo`;
  the check of the PNST 984 constraints `check_sm`, `SMFinding`.

## Version 1.2.1

Added:
- the architecture documents (EXT-ARCH, libcyberiadamlpp 1.2.2): `Architecture`,
  `ArchElement`, `Port`, `Junction`, `Level`, `Connection`, `Record`, `ArchFinding`,
  `ArchException`, the factory, `check_arch`, the `architecture` keyword of `open` and
  `decode`, `diffRecords` and `diffKindConnection`;
- `Vertex.get_color`, `has_color` and `set_color`.

## Version 1.2.0

Added:
- the new API for revision diff (libcyberiadamlpp 1.2).

Fixed:
- the exceptions mirror the hierarchy of the C++ library.

## Version 1.1.0

Added:
- `Document.arrange_geometry`: the layout anew, seeded by the existing
  geometry;
- `DocumentMetainformation.regions_stored` / `set_regions_stored`;
- the routing of the layout: `LayoutRouting` (`layoutRoutingPolyline`, the
  default, or `layoutRoutingOrthogonal`);
- the EXT-FA extension: `FAException` for a finite automaton document
  (`type/ fa`) breaking the EXT-FA rules on a strict load;
- `Comment.update_subject_geometry`, `Comment.update_subject` and
  `Document.update_comment_subject`.

## Version 1.0.8

Added:
- `formatLapki`: the Lapki IDE dialect of Cyberiada 1.0 written for lapki-client and
  lapki-compiler.
- `Document.update_geometry`: the geometry update keeping the drawn elements
  (libhtgeom 1.2); the package requires the 1.0.8 C/C++ libraries and libhtreegeom 1.2.
- `State.set_actions` (from any iterable of actions), `State.clear_actions` and
  `State.remove_action`.
- the tests of the transition colour without geometry and of the wide labels
  inside the reconstructed machine border.

Changed:
- the tests follow the Arena and Lapki documents detected as Cyberiada, the
  non-strict Lapki repairs and the document name cleared by the reset.

Fixed:
- Windows build issues

## Version 1.0.7

Changed:
- the full geometry reconstruction follows the libhtgeom 1.1 layered layout.

Fixed:
- minor fixes.

## Version 1.0.6

The version compatible with `libcyberiadamlpp` 1.0.6 and the CyberiadaML-GraphML 1.0
(PNST_1044-2025) standard.

Added:
- the missing library API: the event propagation, the mutation and the isomorphism details;
- the export options and the yEd dialects on saving;
- the declared geometry format of the document;
- the strict standard checks and the metainformation parameter enums;
- the ctest-based test suite.

Fixed:
- the pybind11 3.x support;
- the misbound methods and the pseudostate class name;
- minor fixes.

## Version 1.0

Stable version of the Python binding library for the `libcyberiadamlpp` project.

Known issues:
- limited standard API based on the C++ library.

