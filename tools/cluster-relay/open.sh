#!/bin/bash
# Open a Git Bash window in which the user logs in to bwUniCluster (OTP, then password).
# The session then runs whatever rc.sh appends to $RELAY_DIR/cmds.sh and logs the output
# to $RELAY_DIR/out.log. Run from Git Bash on the laptop: bash tools/cluster-relay/open.sh
RELAY_DIR=${RELAY_DIR:-$HOME/.uc3-relay}
mkdir -p "$RELAY_DIR" && : > "$RELAY_DIR/cmds.sh" && : > "$RELAY_DIR/out.log"
cat > "$RELAY_DIR/session.sh" <<SESSION
#!/bin/bash
echo "=== Cluster session. Log in below (OTP, then password). Keep this window open. ==="
tail -n +1 -f "$RELAY_DIR/cmds.sh" | ssh -T -o PreferredAuthentications=keyboard-interactive -o ControlMaster=no -o ControlPath=none uc3 'echo __LOGGED_IN__; exec bash -s' 2>&1 | tee -a "$RELAY_DIR/out.log"
echo "=== Session ended. You can close this window. ==="; read
SESSION
(mintty -t "Cluster session" -e /usr/bin/bash "$RELAY_DIR/session.sh" &)
echo "window opened; after login, $RELAY_DIR/out.log shows __LOGGED_IN__"
