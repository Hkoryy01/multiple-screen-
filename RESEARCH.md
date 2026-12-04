# Research and architecture decisions
- MDN WebGL2 instancing: https://developer.mozilla.org/en-US/docs/Web/API/WebGL2RenderingContext/drawArraysInstanced
- MDN video frame callback: https://developer.mozilla.org/en-US/docs/Web/API/HTMLVideoElement/requestVideoFrameCallback
- MDN cross-origin textures: https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/Tutorial/Using_textures_in_WebGL
- GenFarmer's published cloud phone material describes real devices: https://genfarmer.com/blog/cloud-phone-en/ . Its proprietary implementation is not inspected or copied.
- Capacitor Android: https://capacitorjs.com/docs/android ; environment: https://capacitorjs.com/docs/getting-started/environment-setup
- GitHub Pages private repo requirements: https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
WebGL2 instancing is preferred to thousands of video elements. CanvasPattern provides a bounded repeating fallback. WebGPU/native Media3 are future options, not implemented. Browser decoding may be accelerated but is not guaranteed. CORS is required for authorized remote texture sources; protected/social webpage extraction is not implemented.
