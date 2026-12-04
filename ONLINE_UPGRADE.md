# Online multimedia upgrade v0.2.1
Preserves the original WebGL2/CanvasPattern engine and previous browser, reels and integrity labs. Online mode uses a single authorized direct media source or one official YouTube privacy-enhanced player / sandboxed web preview. The first-party mock reel wall composites one video plus synthetic browser chrome into one 360×640 canvas, then shares that texture across the existing 1–10,000 tile renderer. The mock wall has no real platform engagement or browser sessions. External pages/embeds remain single previews: protected iframe pixels are not accessible to the renderer and no extraction or capture of social platforms is attempted. Arbitrary websites may reject framing. Preview controls are disabled when the embedded page owns playback. Stop closes a preview; end session clears app-owned online sources and URLs. Credentialless frames use ephemeral document-scoped storage where supported, not guaranteed incognito or browser-wide cookie deletion. Real private Playwright contexts are used only by the existing fixed localhost lab. Search is one normal external tab. Direct media must support CORS and the device codec; HTTP is allowed only for the current 127.0.0.1 origin in the localhost fixture. Zoom selected centers the selected tile at a bounded magnification.
 
## Research / alternatives
- WebGL2 instanced rendering: https://developer.mozilla.org/en-US/docs/Web/API/WebGL2RenderingContext/drawArraysInstanced
- CORS media: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/crossorigin
- Iframe restrictions: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/iframe
- Credentialless lifetime: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/IFrame_credentialless
- Official YouTube embed: https://developers.google.com/youtube/iframe_api_reference
- Playwright isolated contexts and blocked service workers: https://playwright.dev/docs/api/class-browsercontext
- WebRTC screen capture requires explicit user permission and supported browsers; it is not an unrestricted iframe extraction API: https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getDisplayMedia
- Native Android WebView can provide an interactive single website preview, but is not Chromium incognito and cannot create unlimited independent decoders. Native build and phone runtime are not verified by this web update. No backend is required for the current static application; future authorized internal preview services would require their own isolation and authorization.
 
## Verification
CI runs Node checks and two isolated localhost Chromium contexts, with external request interception and WebSocket blocking. It exercises the actual first-party mock counters, original local video, online wall, direct localhost video, controls and 10,000 simulated states. See the deployment workflow logs for actual pass/fail; external provider playback and device performance are not established by localhost tests.
