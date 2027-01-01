{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
    # shell pakages
    packages = [ pkgs.python314 pkgs.uv];

    UV_PYTHON = "${pkgs.python314}/bin/python3";
    UV_PYTHON_DOWNLOADS = "never";

    shellHook = ''
        uv sync --extra dev && source .venv/bin/activate
    '';
}