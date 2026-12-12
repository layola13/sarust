#!/bin/bash
P=/media/vdb/ruili/sagrep-rsa/probe49029/p8_argv
"$P" hello "a b" "q\"uote" "" "back\\slash" "a/b" "$(printf "nl\nnl")" "$(printf "tb\ttb")" "$(printf "ct\x01x")" "$(printf "\xe4\xbd\xa0\xe5\xa5\xbd")" "[\"json\"]"
echo "rc=$?"
