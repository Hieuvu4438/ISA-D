# Atelier V3 generated design code

Regenerate from repository root: `python automation/define_v3_design.py`, then
`python automation/generate_v3_code.py`.
Validate: `python automation/verify_v3_generated.py`.

Five modules correspond to the design packages. Domain value operations,
controller delegation, payment delegation and inspection validation have authored
generation templates. Protocols declare ports. Checkout orchestration and SQL/
provider infrastructure hooks intentionally raise NotImplementedError until wired
to the existing V2 transactional implementation. This package is an executable
design scaffold, not a replacement production ecommerce application. The V2
full-stack implementation remains in atelier-system/.

UML specifies signatures and relationships; the generator supplies Python syntax.
Method behavior comes from explicit templates, never from class arrows alone.
