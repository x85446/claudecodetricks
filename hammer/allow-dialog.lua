-- Presses a button on a macOS system permission dialog.
--
--   allowDialog.click()                         -- the Local Network prompt
--   allowDialog.click("would like to access")   -- any prompt containing this text
--   allowDialog.click(nil, "Don't Allow")       -- a different button
--
-- Returns the number of dialogs it pressed the button on.

local ax = require("hs.axuielement")

local M = {}

-- Processes that own system permission dialogs.
M.owners = {
  "com.apple.UserNotificationCenter",
  "com.apple.CoreServicesUIAgent",
}

M.prompt = "find devices on local networks"
M.button = "Allow"

local maxDepth = 12

-- Collects a window's static text and its buttons by title.
local function scan(element, found, depth)
  if depth > maxDepth then return end
  local role = element:attributeValue("AXRole")
  if role == "AXStaticText" then
    found.text = found.text .. "\n" .. tostring(element:attributeValue("AXValue") or "")
  elseif role == "AXButton" then
    found.buttons[element:attributeValue("AXTitle") or ""] = element
  end
  for _, child in ipairs(element:attributeValue("AXChildren") or {}) do
    scan(child, found, depth + 1)
  end
end

function M.click(prompt, button)
  prompt = prompt or M.prompt
  button = button or M.button
  local clicked = 0
  for _, bundleID in ipairs(M.owners) do
    for _, app in ipairs(hs.application.applicationsForBundleID(bundleID)) do
      local windows = ax.applicationElement(app):attributeValue("AXWindows") or {}
      for _, window in ipairs(windows) do
        local found = { text = "", buttons = {} }
        scan(window, found, 0)
        local target = found.buttons[button]
        if target and found.text:find(prompt, 1, true) then
          target:performAction("AXPress")
          clicked = clicked + 1
        end
      end
    end
  end
  return clicked
end

return M
