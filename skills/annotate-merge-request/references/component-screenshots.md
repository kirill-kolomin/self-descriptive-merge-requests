# Screenshots in review comments

## Plan the screenshots

Verify that the running application was built from the latest commit in the merge request. Confirm the screen, test data and user role. For a removed component, run the application at the base revision and label the image as the previous interface. Capture the state that demonstrates the change. For example, open the menu so the reviewer can see the new option.

Map each visible component and state to one annotation slug. Use the relevant inline annotation if it explains that state, otherwise use the file annotation. Give responsive layouts a narrow viewport as well. A helper, dependency or test may have no visible result of its own. Do not repeat an identical screenshot across comments.

Keep the plan with your temporary review files, outside the application diff. In `screenshots.json`, map each slug to the exact image descriptions in the reviewer's language.

```json
{
  "player-controls": ["Playback speed menu", "Transcript with the current line selected"],
  "player-gallery": ["Paused recording in the gallery"]
}
```

## Capture the actual component

Use any capture method, including the operating system's screenshot tool, a device capture or browser automation. The screenshot must faithfully show the component's current state **in the running application itself**. A design mockup, an isolated component preview or a screenshot from an unverified build cannot establish that state.

1. Use safe test data. Wait for data, fonts and animations to settle. For a paused video, wait for the seek to finish and verify the media time.
2. Draw a visible border around the exact component during or after capture. Prefer red. Use a different color when it gives better contrast. Keep the component and its border fully visible. Show enough of the surrounding screen to help reviewers locate the component.
3. Crop or mask credentials, sharing links, customer information and internal identifiers. Preserve the appearance and content of the component being explained. Check for clipped text, obstructions and sensitive information, including text inside videos. Discard unsafe captures.

### Optional Playwright helper

If the project already uses Node and Playwright, export `SKILL` as the absolute path of the installed skill. Run this example in the project's browser script after navigating to the relevant screen.

```js
const { captureComponent } = require(process.env.SKILL + "/scripts/capture-component.cjs");
await page.getByRole("button", { name: "Settings", exact: true }).click();
const menu = page.getByRole("dialog", { name: "Settings" });
await menu.getByText("Playback speed").waitFor();
await captureComponent(menu, "review/settings.png", {
  padding: { top: 24, left: 48, bottom: 64, right: 16 },
});
```

The helper uses the caller's browser session, waits for fonts and draws a temporary border without changing the layout. The border defaults to red. Set `outlineColor` to another color the browser recognizes if needed. The helper removes the border even if capture fails.

Use `context` to select a larger region with a Playwright locator. Set `padding` in pixels for all sides or for each side separately. Pass an array of locators in `mask` to hide sensitive content. Use visible elements on the same page. The helper rejects targets outside the crop. Inspect the screenshot to make sure dialogs, fullscreen views or sticky headers do not obscure the component or its border.

## Attach and verify

1. Preview the marked screenshots next to their intended comments. Respect the existing authorization for review updates. Store attachments in an approved location with the same access restrictions as the merge request. Keep screenshots out of the product diff. Never upload private screenshots to a public image host or embed signed links that expire.
2. Add each image on a separate line in the corresponding annotation, above the existing final marker. Use the exact alternative text from the plan. Use a permanent link starting with `https://` or a platform upload path. Keep code links pointed at the reviewed diff.
3. On sync, compare each screenshot with the application at the new revision even when the code fingerprint is unchanged. Use the existing comment's identifier to replace stale images in place. Preserve its prose, links, marker and discussion.
4. Fetch the comments again. Run the usual `sync_state.py` command with `--screenshots /absolute/path/to/screenshots.json`. Check the defects section for missing or repeated images. This checks Markdown presence only. Confirm the image actually renders for reviewers, the border encloses the right element, and the comment is attached to the intended file or line. Report any unverified access or rendering.
5. If the application cannot be run or the capture cannot be verified, report the gap. If attachment access is unavailable, provide the inspected screenshots locally with the annotations they belong to. Keep existing comments intact. State what is ready locally and what has been embedded in the merge request.
