# shellcheck shell=sh
# Installed as /etc/profile.d/elnox.sh. Debian's /etc/profile resets PATH for
# every login shell (`bash -l`, `docker exec <c> bash -l`, ssh, the terminal
# tool's background `bash -lic`), dropping the image's ENV PATH dirs, so bare
# `elnox` exits 127 there. Put them back in the ENV PATH order; dirs a login
# PATH already lists keep their position.
for __elnox_p in /opt/data/.local/bin /opt/elnox/.venv/bin /opt/elnox/bin; do
    case ":$PATH:" in
        *":$__elnox_p:"*) ;;
        *) PATH="$__elnox_p:$PATH" ;;
    esac
done
unset __elnox_p
export PATH
