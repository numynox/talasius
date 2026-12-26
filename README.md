# Talasius

Welcome to the **Talasius** project! This is a static site built with [Hugo](https://gohugo.io/) using the [Blowfish](https://blowfish.page/) theme.

## Prerequisites

Before you begin, ensure you have the following installed on your system:

*   **Hugo**: Version 0.170.0 to 0.173.0. The Blowfish theme supports these versions (see `themes/blowfish/config.toml`); this site is built with 0.173.0.
    *   [Installation Guide](https://gohugo.io/installation/)
    *   Verify with: `hugo version`

## Installation

1.  **Clone the repository**:

    ```bash
    git clone --recursive https://github.com/numynox/talasius.git
    cd talasius
    ```

2.  **Update Submodules** (if you cloned without `--recursive`):

    ```bash
    git submodule update --init --recursive
    ```

## Running Locally

To start the local development server:

```bash
hugo server
```

This will build the site and serve it at `http://localhost:1313` (or another port if 1313 is in use). The server supports live reloading, so changes to content or configuration will automatically update the page.

## Running with Docker

```bash
docker compose up --build
```

This serves the finished site at `http://localhost:8080`. To change the port or the "Upload photos" links, set `TALASIUS_PORT`, `LINK_EN`, `LINK_DE` and `LINK_IT` in a file named `.env`.

The Dockerfile fetches the theme itself. When you update the theme, change the commit in the `Dockerfile` too. When you update Hugo, change the version in the `Dockerfile` and in `.github/workflows/deploy.yml`.

## Configuration

*   **Main Configuration**: The main configuration files are located in `config/_default/`.
*   **Theme**: This site uses the [Blowfish](https://github.com/nunocoracao/blowfish) theme. Theme-specific configuration can be found in `config/_default/params.toml` and other files in that directory.

## Attributions

* The map used on this site (`assets/img/europe.svg`) is based on: [Empty map of Europe.svg](https://commons.wikimedia.org/wiki/File:Empty_map_of_Europe.svg) *by* [Maix](https://commons.wikimedia.org/wiki/User:Maix), Jrcraft Yt, and Bvbv13, licensed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
