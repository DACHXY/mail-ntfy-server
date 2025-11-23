# Mail Ntfy Server

A simple stalwart mail MTA hook handler for ntfy.

## What's The Feature?

📨 Send ntfy notifications by stalwart mail MTA hook!

## How To Run

| ENV        | Desc                                                                                                         |
| ---------- | ------------------------------------------------------------------------------------------------------------ |
| NTFY_URL   | Base Url for ntfy, defaults to `https://ntfy.sh`.                                                            |
| NTFY_TOPIC | Ntfy topic, defaults to `mail`.                                                                              |
| NTFY_RCPTS | Which rcpts should trigger the ntfy, divided by `,`. For example: `NTFY_RCPTS="test1@example,test2@example"` |
| NTFY_USER  | User to ntfy auth. For example `NTFY_USER="user:secret"`.                                                    |

### Normal way

```bash
# Install the requirements firsts (In `requirements.txt`)
cd src/
uvicorn --host 127.0.0.1 --port 31010 main:app
```

Boom, that works. (Should be 😀)

### Nix

```bash
nix run # Run the server

NTFY_TOPIC="mail-wow" nix run --impure # If you want to supply some environment variables
```

### NixOS Module

1. Import NixOS module

   ```nix
   # flake.nix
   {
       inputs = {
           nixpkgs.url = "github:nixos/nixpkgs/nixpkgs-unstable";

           mail-ntfy-server = {
               url = "git+file:///home/danny/projects/mail-ntfy-server";
               inputs.nixpkgs.follows = "nixpkgs"; # optional
           };
       };

       outputs = {self, nixpkgs, mail-ntfy-server, ... }@inputs:{
           nixosConfiguration.YourDevice = nixpkgs.lib.nixosSystem {
               # ...
               modules = [
                   mail-ntfy-server.nixosModules.default
               ];
           }; 
       };
   }
   ```

2. Example configuration:

   ```nix
   { config, ... }:
   { 
       services.mail-ntfy-server = {
         enable = true;
         settings = {
           NTFY_URL = "https://ntfy.sh";
           NTFY_TOPIC = "mail";
           NTFY_RCPTS = [ "test@example.net" ];
           HOST = "127.0.0.1";
           PORT = 31010;
         };
         environmentFiles = [
           # contains `NTFY_USER="user:secret"`
           config.sops.secrets."ntfy".path 
         ];
       };
   }
   ```

## Stalwart Configuration

1. Go to webadmin page
2. `Settings` > `SMTP` > `Inbound` > `MTA Hooks`
3. Create hook

   | Setting       | Value                                          |
   | ------------- | ---------------------------------------------- |
   | Hook Id       | (Whatever you want, for me it's `ntfy`)        |
   | Endpoint URL  | `http://127.0.0.1:31010/` (change to your URL) |
   | Run on stages | `DATA`                                         |

4. All done🎉! Smash the`Save & Reload` button.
