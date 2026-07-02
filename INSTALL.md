# EA LinkedIn Plugin — Install & Use (Cowork)

A step by step guide to install this plugin in the Claude desktop app (Cowork) and use it for LinkedIn. This covers LinkedIn only.

This is private. The plugin installs from this folder on your own computer. Nothing is published anywhere and it is not on any public store.

## What you need first
- The Claude desktop app, on a paid plan, with Cowork.
- Your Notion connected in Claude, signed in to the Electrification Academy workspace (the one with the LinkedIn Content Pieces database).
- Your Google Drive connected in Claude, signed in to the account that can EDIT the shared EA image folder.
- Nothing technical to install. The plugin sets up what it needs on its own (the first image you make takes about a minute while it does that).

## Part 1: Install (once per computer)
1. Unzip the file so you have the `ea-linkedin-marketplace` folder. Put it somewhere you will not delete and note its location.
2. Open the Claude desktop app and start a Cowork chat.
3. In the chat, type this exactly, including the space at the end (do not press Enter yet):
   ```
   /plugin marketplace add 
   ```
   Then drag the `ea-linkedin-marketplace` folder from Finder straight onto the chat box. On a Mac this drops the folder's full path right after the command, so you never have to know or type a path. Now press Enter.
   If the drag does not add any text, get the path another way: in Finder, right-click the folder, hold the Option key, choose "Copy 'ea-linkedin-marketplace' as Pathname," and paste it after the command, then press Enter.
4. Then install:
   ```
   /plugin install ea-linkedin@electrification-academy
   ```
5. If asked, choose User scope.
6. Reload plugins (or quit and reopen Claude).

Check it worked: type `/` in a Cowork chat and you should see EA skills like `ea-linkedin-posting`. After install, Claude copies the plugin into its own storage, so you can move or delete this folder afterward.

## Part 2: One setup habit
Each post has a folder in Google Drive that holds the original photos for that post. When you create the post's row in Notion, paste that folder's link into the `Post Folder URL` field. That lets the plugin find your photos and know where to save images it makes. If it is empty, the plugin will just ask you for the folder link.

## Part 3: Using it for LinkedIn
Chat in plain English in a Cowork chat.

- Draft a post: give it the Notion page for that post and say "Draft the LinkedIn post on this page: <paste the Notion page link>." It reads whatever idea or notes you already put on that page, asks for more if that would make the post better, then drafts in Veronika's voice, runs its no dashes and voice checks, and gives you 5 hook options. It ADDS the draft to that same page and never deletes or overwrites what you already wrote there.
- Choose a hook or revise: "Go with hook 3." / "Make the second paragraph shorter."
- Make an image: "Make an ugly ad image for this post using the workbench photo." It uses your original photo from the post folder and saves the branded image into a new `EA_generated` subfolder in that same folder, then gives you the link.
- Announce a new vendor (still LinkedIn): "Draft a new member announcement for [Vendor]." It asks for the vendor facts it needs (it never invents facts) and can make the NEW MEMBER card.

## What it will and will not touch in Notion
- Will: fill the post body (`Full Copy`) on the row you point it to.
- Will only if you say yes: set Hook, CTA, Status, or add the hook options to the page.
- Will never: overwrite copy you already wrote without asking, create a row on its own, or change your image fields.

## If something does not work
- It cannot see Notion or Drive: reconnect that connector; confirm Notion is the EA workspace and Drive is the account with edit access.
- It cannot find a photo: add a photo to the post's Drive folder and make sure the folder link is in `Post Folder URL`.
- First image is slow: that is a one time setup on that computer; later images are fast.

Questions: send them to Nick.
