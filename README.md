# proteincli

A lightweight Python tool for fetching key structural information about proteins directly from the [RCSB Protein Data Bank](https://www.rcsb.org/) — from your terminal or your own Python scripts.

---

## What it tells you

For any protein in the PDB, `proteincli` can retrieve:

- **Resolution** — how precisely the structure was determined (in Å)
- **Chain count** — how many polymer chains are in the structure
- **Missing residues** — residues present in the sequence but unobserved in the structure
- **Ligands** — whether any small molecules are bound, and their IDs

---

## Installation

Make sure you have Python 3.9+ installed, then:

```bash
pip install proteincli
```

---

## Usage

### From the terminal

Fetch everything about a protein:
```bash
proteincli 1HSG
```

Fetch only specific fields:
```bash
proteincli 1HSG --resolution
proteincli 1HSG --resolution --chains
proteincli 1HSG --ligands --missing-residues
```

Query multiple proteins at once:
```bash
proteincli 1HSG 1TIM 4HHB
proteincli 1HSG 1TIM --resolution --chains
```

### From a Python script

```python
from proteincli.fetcher import fetch_protein

# Get everything
result = fetch_protein("1HSG")
print(result)

# Get only resolution
result = fetch_protein("1HSG", fields=["resolution"])
print(result)

# Loop over multiple proteins
for pdb_id in ["1HSG", "1TIM", "4HHB"]:
    print(fetch_protein(pdb_id))
```

---

## Available fields

| Flag (CLI) | Field name (Python) | Description |
|---|---|---|
| `--resolution` | `resolution` | Structure resolution in Å |
| `--chains` | `chain_count` | Number of polymer chains |
| `--missing-residues` | `missing_residues` | Count of unobserved residues |
| `--ligands` | `ligands` | Ligand IDs, or "No ligands found" |

If no fields are specified, all four are returned by default.

---

## Example output

```
--- 1HSG ---
pdb_id: 1HSG
resolution: 2.0
chain_count: 2
missing_residues: 0
ligands: ['MK1']
```

---

## Data source

All data is fetched in real time from the [RCSB PDB REST API](https://data.rcsb.org).

---

## Requirements

- Python >= 3.9
- `requests`