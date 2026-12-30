#!/bin/bash
# Zapisuje wynik/opoznienia.json w gałęzi „live” jako jedyny commit, żeby repozytorium nie rosło.
set -e
cd wynik; rm -rf .git; git init -q -b live; git add opoznienia.json
git -c user.name=github-actions -c user.email=github-actions@users.noreply.github.com commit -q -m "Opóźnienia"
git push -q --force "https://x-access-token:${TOKEN}@github.com/${GITHUB_REPOSITORY}.git" live
