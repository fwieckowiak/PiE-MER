# setup/env.sh

#!/bin/bash

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# path lgeval
export LgEvalDir="$SCRIPT_DIR/src/lgeval"
export CROHMELibDir="$SCRIPT_DIR/src/lgeval"

# make project sources importable
export PYTHONPATH="$SCRIPT_DIR/src:$PYTHONPATH"

# env path
export PATH="$PATH:$CROHMELibDir/bin:$LgEvalDir/bin"


echo "Project root: $SCRIPT_DIR"
echo "LgEvalDir set to: $LgEvalDir"