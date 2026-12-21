# Alcairn aports

[Русский](README.ru.md)

The `alcairn/` repository contains Alpine APKBUILDs for Camera, Shell, Settings/Hello, the PAM locker, the polkit agent, apk-ostree, its optional OCI helper, and the public Alcard keys. Build the applications on Alpine aarch64 with a native Rust toolchain, alpine-sdk and the development packages declared in each recipe. The Cardputer session package supplies the XDG FileChooser backend and depends on a matching version of `alcard-files` for the Wayland dialog. The key package is architecture-independent.

The client recipe builds `/usr/libexec/apk-ostree/boot` with libostree and GLib, separately from the console executable. The OCI package depends on Cosign 3. A distribution must provision its own trusted Cosign public key in `/usr/lib/apk-ostree/cosign.pub` and keep the signing key outside the image. Recipe validation does not test installed deployments.

## Build and sign

The local directory passed to `prepare-sources.py` must contain the Git repositories named `alcard-session`, `alcairn-libs`, `alcard-camera`, `alcard-files`, `alcard-store`, `alcard-shell`, `alcard-settings`, `alcard-lock`, `alcard-polkit-agent`, and `apk-ostree`. Run the following commands from this checkout as an abuild user with configured signing keys. Python 3.11 or newer and Git are required to prepare the sources.

```sh
python3 prepare-sources.py /path/to/source-repositories
out=$(mktemp -d)
for package in alcard-keys alcard-lock alcard-polkit-agent alcard-camera alcard-hello alcard-shell alcard-files alcard-settings-gui alcard-store alcard-desktop-shell apk-ostree apk-ostree-oci; do
    abuild -C "alcairn/$package" -P "$out" || exit 1
done
printf '%s\n' "$out/alcairn/aarch64"
```

The preparer archives each pinned Git commit, verifies SHA-512 against its APKBUILD and checks the shared-library gitlink where applicable. Each recipe also verifies its inputs during abuild. Cargo uses the committed lockfile. The OCI helper takes its entry point and patches from the pinned apk-ostree archive and applies them to a separately pinned bootc archive. The helper installs the upstream MIT and Apache license files. An offline build needs a populated Cargo cache for every dependency, including bootc Git dependencies, and its checked archive in `SRCDEST`.

Each completed abuild signs its APK and updates the signed `APKINDEX.tar.gz`. To use the finished repository in a disposable Alpine system, install the trusted RSA public key through an existing trust channel and add the repository URL or mounted directory ending in `/alcairn` to `/etc/apk/repositories`, alongside the matching Alpine main and community repositories. Then run `apk update` and install packages by name. Keep the signing key in the builder's abuild configuration.

## Updating a recipe

Select the source commit and check its lockfile. For an application using alcairn-libs, read the exact gitlink with `git ls-tree COMMIT vendor/alcairn-libs`. Update the revision variables, archive names and SHA-512 in the APKBUILD. To calculate the digest, use the archive format below with the project directory name and full commit ID. Advance the APK version or revision for changed package inputs.

```sh
git -C "$project" -c tar.umask=0022 archive --format=tar --prefix="$name-$commit/" "$commit" | sha512sum
```

The apk-ostree recipes are canonical here. The client check runs Rust tests and exercises argument rejection and JSON status. The OCI recipe verifies the embedded glue checksums and tests malformed transfers against the built helper. These test binaries stay in the build directory. Run signed transport and boot tests separately in disposable systems.
