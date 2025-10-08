find ./markdown -name "*.md" | sort -n > list.txt

time pandoc --file-scope "$(cat list.txt)" \
  -f markdown -t epub \
  --metadata-file=./metadata.yml \
  --top-level-division=chapter --split-level=1 --toc \
  -o anna-publications.epub
  #  --number-sections
