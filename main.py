import argparse
from pathlib import Path
import polars as pl


def check_backups(source: pl.DataFrame, backup: pl.DataFrame) -> pl.DataFrame:
    """
    source にあって backup にないファイルを抽出する
    file_name, sha256 が合致してたらOKとする
    """
    return source.join(
        backup.select(["file_name", "sha256"]), on=["file_name", "sha256"], how="anti"
    )


def main():
    parser = argparse.ArgumentParser(
        description="Check if all files in source is properly backed up"
    )
    parser.add_argument(
        "source", type=Path, help="Path to the file listing the source(CSV format)."
    )
    parser.add_argument(
        "backup", type=Path, help="Path to the file listing the backup (CSV format)."
    )
    parser.add_argument(
        "--out",
        "-o",
        type=Path,
        default=None,
        help="Path to save the resulting data. If not provided, prints to stdout.",
    )

    args = parser.parse_args()

    src = pl.read_csv(args.source)
    backup = pl.read_csv(args.backup)

    result_df = check_backups(src, backup)

    if args.out is not None:
        result_df.write_csv(args.out)
        print(f"Result saved to {args.out}")
    else:
        with pl.Config(tbl_rows=-1, tbl_cols=-1):
            print(
                result_df.sort("rel_path").select(
                    ["rel_path", "modified", "size", "sha256"]
                )
            )


if __name__ == "__main__":
    main()
