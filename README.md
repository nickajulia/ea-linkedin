# EA LinkedIn Plugin

A Claude Code / Cowork plugin for Electrification Academy that helps draft LinkedIn posts in Dr. Veronika Wright's voice and generate branded post images. It uses Notion as the source of truth and Google Drive for images.

This repo is a Claude plugin **marketplace**. Installing it does not publish anything and does not send your data anywhere; the plugin runs locally in your own Claude, using your own Notion and Google Drive connectors.

## Install (in the Claude desktop app, Cowork)

In a Cowork chat:

```
/plugin marketplace add nickajulia/ea-linkedin
/plugin install ea-linkedin@electrification-academy
```

Choose **User** scope if asked, then reload plugins (or restart Claude).

To update later, when a new version is pushed here:

```
/plugin update ea-linkedin
```

## What you need connected

- **Notion**, signed in to the Electrification Academy workspace (the LinkedIn Content Pieces database).
- **Google Drive**, signed in to the account that can edit the shared EA image folder.

## Full guide

See **[INSTALL.md](INSTALL.md)** for the step by step install and LinkedIn usage walkthrough (drafting posts, making images, the new-member card).

## What it will and will not do in Notion

- Adds the drafted post body to the specific Notion page you give it.
- Never deletes or overwrites your existing notes or fields; anything beyond the body it asks about first.
- Image generation writes files to an `EA_generated` subfolder inside the post's Drive folder and does not modify Notion.
