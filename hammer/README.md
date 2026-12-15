# hammer

Hammerspoon automation for this Mac. `~/.hammerspoon` is a symlink to this directory.

## Install

```bash
ln -s "$PWD/hammer" ~/.hammerspoon
open -a Hammerspoon
```

Grant Hammerspoon Accessibility access in **System Settings > Privacy & Security > Accessibility**.

## Press Allow on a permission dialog

```bash
hs -c 'allowDialog.click()'                        # the Local Network prompt
hs -c 'allowDialog.click("would like to access")'  # any prompt containing this text
hs -c 'allowDialog.click(nil, "Don'"'"'t Allow")'  # a different button
```

The command prints the number of dialogs it pressed the button on.
