{
  description = "A simple stalwart mail MTA hook handler for ntfy.";

  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/nixpkgs-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs =
    {
      self,
      nixpkgs,
      flake-utils,
    }:
    flake-utils.lib.eachDefaultSystem (
      system:
      let
        pkgs = nixpkgs.legacyPackages.${system};
        inherit (pkgs) lib;
        python3 = (
          pkgs.python312.withPackages (
            ps: with ps; [
              fastapi
              pydantic
              httpx
              uvicorn
            ]
          )
        );
      in
      {
        devShells.default = pkgs.mkShell {
          name = "mail-ntfy-webhook";
          packages = [
            python3
          ];
        };

        packages.default = pkgs.writeShellScriptBin "mail-ntfy-webhook-server" ''
          export PATH="${python3}/bin"

          cd "${./src}"
          ${lib.getExe' python3 "uvicorn"} main:app --host ''\${HOST:-127.0.0.1} --port ''\${PORT:-31010}
        '';
      }
    )
    // {
      nixosModules.default =
        {
          pkgs,
          lib,
          config,
          ...
        }:
        let
          inherit (lib)
            types
            mkOption
            mkEnableOption
            concatStringsSep
            literalExpression
            ;
          cfg = config.services.mail-ntfy-server;
        in
        {
          options.services.mail-ntfy-server = {
            enable = mkEnableOption "Enable simple mail ntfy server";
            package = mkOption {
              type = types.package;
              default = self.packages."${pkgs.stdenv.hostPlatform.system}".default;
            };
            settings = {
              NTFY_URL = mkOption {
                type = types.str;
                default = "https://ntfy.net.dn";
                description = "Ntfy base url";
              };
              NTFY_TOPIC = mkOption {
                type = types.str;
                default = "mail";
                description = "Ntfy topic";
              };
              NTFY_RCPTS = mkOption {
                type = with types; listOf str;
                default = [ ];
                description = "Which rcpts should trigger the ntfy.";
                apply = (rcpts: concatStringsSep "," rcpts);
              };
              HOST = mkOption {
                type = with types; str;
                default = "127.0.0.1";
                description = "Server listen host";
                example = "0.0.0.0";
              };
              PORT = mkOption {
                type = with types; port;
                default = 31010;
                description = "Server listen port";
                apply = (port: toString port);
              };
              CA_BUNDLE_PATH = mkOption {
                type = with types; path;
                default = config.security.pki.caBundle;
                description = "CA bundle to trust";
              };
            };
            environmentFiles = mkOption {
              type = with types; listOf path;
              default = [ ];
              description = "Environment files to store secrets.";
              example = literalExpression ''
                [
                  (pkgs.writeText "secret-env" ''\'''\'
                    NTFY_USER="user:secret" # Used for ntfy auth
                  ''\'''\')
                ]
              '';
            };
          };

          config = lib.mkIf cfg.enable {
            systemd.services.mail-ntfy-server = {
              wantedBy = [ "multi-user.target" ];
              serviceConfig = {
                ExecStart = "${lib.getExe cfg.package}";
                EnvironmentFile = cfg.environmentFiles;
              };
              environment = cfg.settings;
              restartTriggers = cfg.environmentFiles;
            };
          };
        };
    };
}
