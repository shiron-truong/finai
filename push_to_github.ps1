# Script to push code to GitHub
# Usage: .\push_to_github.ps1 -RepoName "your-repo-name"

param(
    [Parameter(Mandatory=$true)]
    [string]$RepoName
)

Write-Host "=== Balance - Push to GitHub ===" -ForegroundColor Cyan
Write-Host ""

# Check if remote already exists
$remoteExists = git remote get-url origin 2>$null
if ($remoteExists) {
    Write-Host "Remote 'origin' already exists: $remoteExists" -ForegroundColor Yellow
    $overwrite = Read-Host "Do you want to overwrite it? (y/n)"
    if ($overwrite -eq "y") {
        git remote remove origin
    } else {
        Write-Host "Cancelled." -ForegroundColor Red
        exit
    }
}

# Add remote
$remoteUrl = "https://github.com/shiron-truong/$RepoName.git"
Write-Host "Adding remote: $remoteUrl" -ForegroundColor Green
git remote add origin $remoteUrl

# Rename branch to main if needed
$currentBranch = git branch --show-current
if ($currentBranch -ne "main") {
    Write-Host "Renaming branch from '$currentBranch' to 'main'..." -ForegroundColor Green
    git branch -M main
}

# Check if there are uncommitted changes
$status = git status --porcelain
if ($status) {
    Write-Host "Warning: You have uncommitted changes!" -ForegroundColor Yellow
    Write-Host "Files:" -ForegroundColor Yellow
    Write-Host $status
    $commit = Read-Host "Do you want to commit them now? (y/n)"
    if ($commit -eq "y") {
        $message = Read-Host "Enter commit message (or press Enter for default)"
        if ([string]::IsNullOrWhiteSpace($message)) {
            $message = "Update: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
        }
        git add .
        git commit -m $message
    }
}

# Push to GitHub
Write-Host ""
Write-Host "Pushing to GitHub..." -ForegroundColor Green
Write-Host "You will be prompted for GitHub credentials." -ForegroundColor Yellow
Write-Host "Username: shiron-truong" -ForegroundColor Cyan
Write-Host "Password: Use Personal Access Token (not your GitHub password)" -ForegroundColor Cyan
Write-Host ""

git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "Success! Your code has been pushed to GitHub." -ForegroundColor Green
    Write-Host "Repository URL: https://github.com/shiron-truong/$RepoName" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "Push failed. Please check:" -ForegroundColor Red
    Write-Host "1. Repository exists on GitHub: https://github.com/shiron-truong/$RepoName" -ForegroundColor Yellow
    Write-Host "2. You have correct credentials" -ForegroundColor Yellow
    Write-Host "3. You have push permissions" -ForegroundColor Yellow
}

