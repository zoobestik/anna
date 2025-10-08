## Overview

This project crawls, downloads, and converts articles by journalist Anna Politkovskaya from
[politkovskaya.novayagazeta.ru](https://politkovskaya.novayagazeta.ru/pub/pub.shtml) into multiple formats for
preservation and easier access. The tool processes the content through a pipeline that generates HTML, Markdown, and ultimately an EPUB book.

## Features
 - Chronological Organization: Articles are organized by year (1998–2006)
 - Book Generation: Creates a complete EPUB book of all publications

## Project Structure
- `src/cache/` - Raw cached HTML from the website
- `src/html/` - Processed HTML files
- `src/markdown/` - Converted Markdown files
- `main.py` - Main crawler script
- `book.toml` - mdBook configuration
- `metadata.yml` - Book metadata for EPUB generation
- `pandoc.sh` / `mdbook.sh` - Build scripts for book generation

## Purpose

This project serves as a digital preservation effort for the important journalistic work of Anna Politkovskaya,
ensuring her articles remain accessible for researchers, historians, and readers.

_**Note**: This is an archival/educational project for preserving historical journalism._
