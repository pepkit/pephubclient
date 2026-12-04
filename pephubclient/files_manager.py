import os
import tempfile
import zipfile
from contextlib import suppress
from pathlib import Path

import pandas
import toml
import yaml

from pephubclient.constants import CachedToken
from pephubclient.exceptions import PEPExistsError


class FilesManager:
    @staticmethod
    def save_token_data(path: str, token: CachedToken) -> None:
        """
        Save cached token data (tokens + base url) to provided path as TOML.

        Writes a temporary file and renames it over the old one, so a crash
        cannot leave a half-written file or lose a refreshed token. The file is
        readable by its owner only.
        """
        folder = os.path.dirname(path) or "."
        Path(folder).mkdir(parents=True, exist_ok=True)
        fd, tmp_path = tempfile.mkstemp(dir=folder, prefix=".jwt-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w") as f:
                toml.dump(token.model_dump(), f)
            os.replace(tmp_path, path)
        except BaseException:
            with suppress(FileNotFoundError):
                os.remove(tmp_path)
            raise

    @staticmethod
    def load_token_data(path: str) -> CachedToken:
        """
        Load cached token data from the TOML file, or return defaults if missing.
        """
        with suppress(FileNotFoundError):
            with open(path, "r") as f:
                return CachedToken(**toml.load(f))
        return CachedToken()

    @staticmethod
    def create_project_folder(
        parent_path: str,
        folder_name: str,
    ) -> str:
        """
        Create new project folder.

        Args:
            parent_path: Parent path to create folder in.
            folder_name: Folder name.

        Returns:
            The created folder path.
        """
        if parent_path:
            if not Path(parent_path).exists():
                raise OSError(
                    f"Parent path does not exist. Provided path: {parent_path}"
                )
        folder_path = os.path.join(parent_path or os.getcwd(), folder_name)
        Path(folder_path).mkdir(parents=True, exist_ok=True)
        return folder_path

    @staticmethod
    def save_yaml(config: dict, full_path: str, not_force: bool = False) -> None:
        FilesManager.check_writable(path=full_path, force=not not_force)
        with open(full_path, "w") as outfile:
            yaml.dump(config, outfile, default_flow_style=False)

    @staticmethod
    def save_pandas(
        df: pandas.DataFrame, full_path: str, not_force: bool = False
    ) -> None:
        FilesManager.check_writable(path=full_path, force=not not_force)
        df.to_csv(full_path, index=False)

    @staticmethod
    def file_exists(full_path: str) -> bool:
        return os.path.isfile(full_path)

    @staticmethod
    def delete_file_if_exists(filename: str) -> None:
        with suppress(FileNotFoundError):
            os.remove(filename)
            print(
                f"\033[38;5;11m{f'File was deleted successfully -> {filename}'}\033[0m"
            )

    @staticmethod
    def check_writable(path: str, force: bool = True) -> None:
        if not force and os.path.isfile(path):
            raise PEPExistsError(f"File already exists and won't be updated: {path}")

    @staticmethod
    def save_zip_file(files_dict: dict, file_path: str, force: bool = False) -> None:
        """
        Save zip file with provided files as dict.

        Args:
            files_dict: Dict with files to save, e.g. {"file1.txt": "file1 content"}.
            file_path: Filename to save zip file to.
            force: Overwrite file if it exists.
        """
        FilesManager.check_writable(path=file_path, force=force)
        with zipfile.ZipFile(
            file_path, mode="w", compression=zipfile.ZIP_DEFLATED
        ) as zf:
            for name, res in files_dict.items():
                zf.writestr(name, str.encode(res))
