# One Elementary

Open index.html with the adjacent CSS, JS and assets. The single-file version embeds all of them. There are no CDN requests. One full-card wallpaper is used for each system.

The core flow uses HTML and CSS so viewers that disable scripting can still render the wallpaper, show the confirmation and simulate the switch. JavaScript adds touch swipes, keyboard support, preference storage and the native hook. The demo does not restart hardware. Editing the two static articles changes the system cards.

The custom twin-pane icon is used for launcher and browser shortcuts. The official white elementary OS mark is embedded inside the HTML, with a copy in assets/elementary.svg. Serve this folder via HTTPS to use the web manifest. Motion respects the system preference as well as Reduce motion under Settings → About.

## Settings

One Elementary is the app name. The system cards are elementary OS and One UI 9. The OneOS 0.11 build and Galaxy Tab S10 FE device details match the reference screen and are sample values. Boot previews never request a switch. Cleanup affects only the demo activity list and simulated setup state. Last session lists events from the current page. No device files or system logs are read. The 60 or 90 Hz choice is a stored demo preference. Physical display changes, root access, volume buttons and image installation need a native implementation. Local preferences use browser storage when available.

## App integration

For Android WebView, prefer loading the bundled HTML from app assets through WebViewAssetLoader. For the one-file version you can also use loadDataWithBaseURL with a trusted app origin, text/html and UTF-8. Avoid a raw HTML string passed to loadData, which can truncate a page at a # character. Allow images. Only enable scripting and expose a native bridge for trusted bundled content. Validate the system IDs in your app.

Define the existing window.OneOSHost interface before switcher.js, or before the script block in the standalone file.

```js
window.OneOSHost = {
  current: 'one',
  device: 'Galaxy Tab S10 FE',
  async requestSwitch({from, to, picture}) {
    // Replace this stub with your native handoff.
    return false;
  }
};
```

System IDs remain one and elementary. The picture IDs are bloom (Galaxy Tab S10 FE) and dome (Half Dome). The callback runs on confirmation. Return true for a successful handoff. Returning false or rejecting restores the previous system. Set current from your host each time the app opens. Keep the credits with the artwork and font.
