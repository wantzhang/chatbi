param(
  [string]$remote = "https://github.com/wantzhang/chatbi"
)
Set-Location (Split-Path $PSScriptRoot -Parent)
git init
git config user.name "wantzhang"
git config user.email "wantzhang@users.noreply.github.com"
git add -A
git commit -m "chore: init repo; add docs and .gitignore"
git branch -M main
if ($remote -ne "") {
  if ((git remote) -notcontains "origin") {
    git remote add origin $remote
  } else {
    git remote set-url origin $remote
  }
  git push -u origin main
}
