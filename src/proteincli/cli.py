#cli.py is a thin wrapper interface to be invoked ONLY WHEN the user uses proteincli as a command line tool
import argparse
from proteincli.fetcher import fetch_protein

def main():
    parser = argparse.ArgumentParser(
        description="Fetch protein info from the PDB database."
    )

    # One or more PDB IDs
    parser.add_argument(
        "pdb_ids",
        nargs="+",
        help="One or more PDB IDs (e.g. 1HSG 1TIM)"
    )

    # Optional field flags
    parser.add_argument("--resolution", action="store_true", help="Return resolution")
    parser.add_argument("--chains", action="store_true", help="Return chain count")
    parser.add_argument("--ligands", action="store_true", help="Return ligand info")
    parser.add_argument("--missing-residues", action="store_true", help="Return missing residues")

    args = parser.parse_args()

    # Build fields list from flags
    field_map = {
        "resolution": args.resolution,
        "chain_count": args.chains,
        "ligands": args.ligands,
        "missing_residues": args.missing_residues,
    }
    fields = [f for f, selected in field_map.items() if selected] or None

    # Fetch and print for each PDB ID
    for pdb_id in args.pdb_ids:
        print(f"\n{"\033[96m"}--- {pdb_id.upper()} ---{"\033[0m"}")
        try:
            result = fetch_protein(pdb_id, fields=fields)
            for key, value in result.items():
                print(f"{key}: {value}")
        except ValueError as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()