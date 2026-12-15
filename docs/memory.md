# Orange Pi ARM64

The `release/orangepi` branch publishes the image to GHCR after the tests pass and the server starts successfully. Compose uses the internal network. Configure Suwayomi on the same network to use `http://flaresolverr:8191`. To roll back, pin the previously validated `orangepi-<sha>` tag.

After publishing the image, CI tags the release commit as `v<version>-<12-character SHA>-orangepi`. The SHA distinguishes builds that share the same package version. The suffix keeps Git tags separate from upstream releases.

The HTTP status of `POST /v1` indicates the service outcome. `solution.status` reports the final document's HTTP status through `PerformanceNavigationTiming.responseStatus` and defaults to 0 when unavailable. The browser provides the effective MIME type but may lack access to the original headers. For valid JSON, FlareSolverr uses the text from the viewer. For HTML, it uses the serialized DOM. It adds no `result` field to the origin data.

On Linux, run `PYTHONPATH=src python3 -m unittest discover -s tests`. Check the logs for status, format, and duration. Avoid publishing cookies, full URLs, or response bodies.

## Troubleshooting HTTP errors

`LOG_ERROR_CATEGORY=true` enables classification of JSON documents with HTTP status codes of 400 or higher using a limited set of categories. This feature is off by default. The `unknown` label means the text matches no known category. Never log the original text. The `/v1` API remains unchanged.

On December 14, 2026, the popular titles query in Comix 1.6.70 received an HTTP 403 JSON response containing the terms `invalid` and `token`. The `invalid_token` category covers explicit invalid token messages. The token's origin remains unknown. MangaDex returned 20 titles on the same replica.
