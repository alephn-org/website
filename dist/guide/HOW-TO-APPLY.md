# Apply ARL 1.0 to a project

Use this guide if you hold the relevant rights and want to make eligibility depend on the provider practices described in Sections 1–6. [ARL 1.0](ARL-1.0.txt) permits commercial and proprietary use by eligible licensees. Its entity-level conditions make it unsuitable for projects that require an OSI-approved open source license. Review those conditions with counsel before adopting it at scale.

## 1. Decide which material you can license

Identify the copyright holders and the rights they can grant. Check contributor permissions, prior licensing commitments and dependencies. Obtain any required consent before changing terms. Existing grants remain subject to their designated terms. Mark the first release using ARL and list the files, documentation, data or other materials it covers. Keep third-party notices, assets and dependencies under their own applicable terms.

## Apply from the project root

Run one command from the project root to create [LICENSE.md](templates/LICENSE.md). In GitHub, open the file outline to jump to a section. The numbered references link to the relevant sections within the file. Each command points to a fixed revision of the [scripts](https://github.com/alephn-org/licenses/tree/d192cfa5561c58f932e8e918ff48d618844e7096). Review that revision before running it. The script checks the embedded English license before writing it.

**macOS or Linux**

~~~sh
curl -fsSL https://raw.githubusercontent.com/alephn-org/licenses/d192cfa5561c58f932e8e918ff48d618844e7096/arl.sh | sh -s -- new-md
~~~

**Windows PowerShell**

~~~powershell
& ([scriptblock]::Create((curl.exe -fsSL https://raw.githubusercontent.com/alephn-org/licenses/d192cfa5561c58f932e8e918ff48d618844e7096/arl.ps1 | Out-String))) new-md
~~~

For a plain-text `LICENSE`, use `new` in place of `new-md`. To replace an existing license, use `replace`. Confirm that you have the right to change the terms and preserve third-party notices. On Unix the script needs `sha256sum` or `shasum`.

- Both creation commands stop when a license is already present. `replace` needs one file named LICENSE, LICENCE or COPYING, optionally ending in .txt or .md. The scripts preserve the filename and write Markdown for a `.md` file or plain text otherwise. They stop on ambiguous notices and links.
- Check the printed project path and target. Type `REPLACE` to proceed. Any other answer cancels. An identical ARL file stays unchanged.
- The script saves a separate `.arl-backup-…` copy of the previous file. Copy that file back to the original path to undo the change. Keep the backup out of the release.
- Restore required attribution and copyright notices from the previous license in an appropriate file before distribution. Check the grant, README, source headers and package declarations. An earlier release keeps its original grant.

## 2. Include the license and identify the grant

For manual installation, copy [LICENSE.md](templates/LICENSE.md) into your project root. If you prefer [plain text](ARL-1.0.txt), save it as `LICENSE` and adjust the README link and package paths below to match. Leave the sample appendix inside that copy unchanged. Add a notice in your own README and replace the bracketed fields below. State any exclusions explicitly.

```markdown
## License

Copyright (c) [yyyy] [name]

[Specify the covered material and the first applicable release] is licensed
under the [AlephN Reciprocal License, Version 1.0 (ARL-1.0)](LICENSE.md).
The complete text is also available at https://github.com/alephn-org/licenses/releases/tag/v1.0.0.
[List any exclusions and where their separate terms can be found.]

SPDX-License-Identifier: LicenseRef-AlephN-ARL-1.0
```

For a repository with several licenses, keep the full text in `LICENSES/LicenseRef-AlephN-ARL-1.0.txt` and adjust the links and packaging paths accordingly. Map each file or directory to its terms. For binary weights or datasets use an accompanying notice in the distribution and describe the scope in the model or dataset card.

## 3. Add file notices where useful

The appendix is informational. File headers are useful when a source file might travel separately. Replace the year and rights holder and keep any existing required notices. Put headers after a shebang or another required file preamble.

### Python, Ruby, shell and YAML

```python
# Copyright (c) [yyyy] [name]
# Licensed under the AlephN Reciprocal License, Version 1.0 (ARL-1.0).
# https://alephn.org/licenses/arl-1.0
# SPDX-License-Identifier: LicenseRef-AlephN-ARL-1.0
```

### C, C++, Java, JavaScript, TypeScript, Go, Swift and Rust

```rust
// Copyright (c) [yyyy] [name]
// Licensed under the AlephN Reciprocal License, Version 1.0 (ARL-1.0).
// https://alephn.org/licenses/arl-1.0
// SPDX-License-Identifier: LicenseRef-AlephN-ARL-1.0
```

### CSS

```css
/*
 * Copyright (c) [yyyy] [name]
 * Licensed under the AlephN Reciprocal License, Version 1.0 (ARL-1.0).
 * https://alephn.org/licenses/arl-1.0
 * SPDX-License-Identifier: LicenseRef-AlephN-ARL-1.0
 */
```

### HTML and Markdown

```html
<!--
Copyright (c) [yyyy] [name]
Licensed under the AlephN Reciprocal License, Version 1.0 (ARL-1.0).
https://alephn.org/licenses/arl-1.0
SPDX-License-Identifier: LicenseRef-AlephN-ARL-1.0
-->
```

## 4. Package the license

`LicenseRef-AlephN-ARL-1.0` is a project-defined reference. It has no entry of its own on the SPDX License List. Use the standard file field for each package ecosystem. The optional custom fields below retain the reference for your own tooling. Registry clients may ignore those fields.

### npm · package.json

Merge these properties into the package manifest. Place the full `LICENSE.md` beside the manifest in each published package.

```json
{
  "license": "SEE LICENSE IN LICENSE.md",
  "x-spdx-license-identifier": "LicenseRef-AlephN-ARL-1.0"
}
```

The [npm package documentation](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/#license) recommends a file reference for a custom license. Use `npm pack --dry-run` from the package directory and confirm that `LICENSE.md` appears in the contents.

### Rust · Cargo.toml

Merge the following keys into the existing tables. Omit the `license` key when using `license-file`.

```toml
[package]
license-file = "LICENSE.md"

[package.metadata.alephn]
spdx-license-identifier = "LicenseRef-AlephN-ARL-1.0"
```

The [Cargo manifest reference](https://doc.rust-lang.org/cargo/reference/manifest.html#the-license-and-license-file-fields) describes the license file path relative to the manifest. Check `cargo package --list` for the license in the crate. For a workspace, verify each published package separately.

### SPDX documents

Use the exact custom reference in expressions where the tooling supports it. In an SPDX 2.3 document, include an entry in `hasExtractedLicensingInfos` with `licenseId` set to `LicenseRef-AlephN-ARL-1.0` and `extractedText` containing the complete license. The [SPDX 2.3 specification](https://spdx.github.io/spdx-spec/v2.3/other-licensing-information-detected/) describes those fields. Check what your scanner actually exports. A custom identifier alone cannot carry the terms.

## 5. Check the distribution

- Preserve applicable copyright, patent, attribution and licensing notices. Include a copy of the license or a durable reference to its complete text.
- Identify distributed modifications. For example, add a dated entry to a changes file that names the modified files and describes the change.
- Keep original grants intact when licensing independently protected contributions separately. Check the notices in the actual archive or installer.
- Review eligibility whenever relevant provider practices or affiliate arrangements change. Ordinary distribution does not require investigating every recipient. Section 6 prohibits knowingly enabling unauthorized Covered Acts.

For the design rationale, see [RFC-0001](https://alephn.org/rfc/0001/). Ask public questions in [GitHub Discussions](https://github.com/alephn-org/rfcs/discussions). Direct requests for separate permission to the relevant rights holder.
