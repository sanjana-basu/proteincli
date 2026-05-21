#fetcher.py fetches data from RCSB, parses the JSON, returns a clean python dictionary. 
#fetcher.py is called directly if the user uses proteincli as a python library (we import fetch_protein from proteincli), skipping over cli.py
import requests

BASE_URL = "https://data.rcsb.org/rest/v1/core"

def fetch_protein(pdb_id, fields=None):
    pdb_id = pdb_id.upper()
    result = {}

    # endpoint 1: core entry
    entry_url = f"{BASE_URL}/entry/{pdb_id}"
    entry_resp = requests.get(entry_url)

    if entry_resp.status_code != 200:
        raise ValueError(f"PDB ID '{pdb_id}' not found.")

    entry_data = entry_resp.json()
    entry_info = entry_data.get("rcsb_entry_info", {})
    container = entry_data.get("rcsb_entry_container_identifiers", {})

    # resolution
    resolution_list = entry_info.get("resolution_combined", [])
    resolution = resolution_list[0] if resolution_list else None

    # chain count
    chain_count = entry_info.get("deposited_polymer_entity_instance_count", 0)

    # ligands
    ligand_ids = container.get("non_polymer_entity_ids", [])
    if ligand_ids:
        ligand_names = []
        for lig_id in ligand_ids:
            lig_url = f"{BASE_URL}/nonpolymer_entity/{pdb_id}/{lig_id}"
            lig_resp = requests.get(lig_url)
            if lig_resp.status_code == 200:
                lig_data = lig_resp.json()
                name = (
                    lig_data
                    .get("pdbx_entity_nonpoly", {})
                    .get("comp_id", lig_id)
                )
                ligand_names.append(name)
        ligands = ligand_names if ligand_names else "No ligands found"
    else:
        ligands = "No ligands found"

    # endpoint 2: missing residues per chain
    polymer_ids = container.get("polymer_entity_ids", [])
    missing_residues = 0

    for entity_id in polymer_ids:
        # get chain IDs for respective entity
        entity_url = f"{BASE_URL}/polymer_entity/{pdb_id}/{entity_id}"
        entity_resp = requests.get(entity_url)
        if entity_resp.status_code != 200:
            continue
        entity_data = entity_resp.json()
        chain_ids = (
            entity_data
            .get("rcsb_polymer_entity_container_identifiers", {})
            .get("asym_ids", [])
        )
        for chain_id in chain_ids:
            instance_url = f"{BASE_URL}/polymer_entity_instance/{pdb_id}/{chain_id}"
            instance_resp = requests.get(instance_url)
            if instance_resp.status_code != 200:
                continue
            instance_data = instance_resp.json()
            gaps = (
                instance_data
                .get("rcsb_polymer_entity_instance_container_identifiers", {})
                .get("auth_to_entity_poly_seq_mapping", [])
            )
            # missing = positions in sequence with no auth mapping
            missing_residues += gaps.count(None) if gaps else 0

    # build result dict
    all_fields = {
        "resolution": resolution,
        "chain_count": chain_count,
        "missing_residues": missing_residues,
        "ligands": ligands,
    }

    if fields is None:
        result = all_fields
    else:
        result = {f: all_fields[f] for f in fields if f in all_fields}

    return result