#!/bin/bash

# Team Skills Definition
SKILLS=(
  "github"
  "Python"
  "Java"
  "Golang"
  "React"
  "Angular"
  "Backend"
  "Frontend"
  "Product owner"
  "Manager"
  "Architect"
  "QA engineer"
  "Product Manager"
  "Product Designer"
)

# Display all skills
echo "Available Skills:"
for i in "${!SKILLS[@]}"; do
  echo "$((i+1)). ${SKILLS[$i]}"
done
