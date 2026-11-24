# Sublime Text Highlight Palette Plugin

A Sublime Text plugin that allows you to highlight selected text using a customizable palette of colours. Highlights are saved and restored when documents are reopened.

## Features

- Highlight selected text using six different colours.
- Remove existing highlights.
- Preserve highlights when reopening documents.
- Apply multiple highlights within the same document.
- Store highlight data centrally.

## Available Colours

- Yellow - `#FFF2A8`
- Green - `#B7F7C1`
- Blue - `#B8DEFF`
- Pink - `#FFC0CB`
- Purple - `#DCC6FF`
- Orange - `#FFD0A3`

## Requirements

- Sublime Text 4

## Installation

1. Download or clone this repository.
2. In Sublime Text, select **Preferences → Browse Packages**.
3. Open the `User` directory.
4. Copy the following files into the `User` directory:
   - `highlight_palette.py`
   - `HighlightPalette.sublime-commands`
   - `HighlightPalette.sublime-color-scheme`
5. Restart Sublime Text.

## Usage

Open the Command Palette with `Ctrl + Shift + P` and search for:

- Show Highlight Palette
- Remove Text Highlight

## Colour Scheme

This repository includes `HighlightPalette.sublime-color-scheme`.

To activate it:

1. Open **Preferences → Select Color Scheme**.
2. Select **Highlight Palette**.

The colour scheme extends Sublime Text's built-in Mariana colour scheme and provides the six highlight colours.