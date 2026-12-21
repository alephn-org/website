# License catalog · 21 December 2026

[assets/catalog.json](assets/catalog.json) contains 158 choices for side-by-side comparison. A choice can be a license text, a particular variant, a public domain instrument or an option about future versions. **126** counts records in the OSI directory snapshot. **158** counts options in this guide. Several options share a base text.

## Sources and scope

| Origin | Records | Basis |
| --- | ---: | --- |
| OSI | 126 | All records from the [Open Source Initiative license API](https://opensource.org/api/license), including retired, superseded and project-specific items. Each link follows the record's HTML reference. |
| SPDX | 23 | Additional non-deprecated identifiers flagged as OSI approved in the [SPDX License List](https://spdx.org/licenses/licenses.json) 3.29.0, released 16 September 2026. These include 17 versions or variants and six GNU later-version options. |
| Other | 6 | CC0 1.0, CC BY 4.0, CC BY-SA 4.0, ODbL 1.0, ODC-By 1.0 and PDDL 1.0. Their SPDX links lead to the relevant terms. |
| Service | 2 | [BUSL-1.1](https://spdx.org/licenses/BUSL-1.1.html) and [SSPL-1.0](https://spdx.org/licenses/SSPL-1.0.html) are source-available options for production or service use. Neither has OSI approval. |
| AlephN | 1 | [ARL 1.0](content/ARL-1.0.txt), a source-available license with entity-level conditions. It has no OSI approval. Its custom reference is `LicenseRef-AlephN-ARL-1.0`. |

Use the [versioned SPDX data](https://github.com/spdx/license-list-data/tree/v3.29.0) to check identifiers and text, and the [OSI directory](https://opensource.org/licenses) to verify an approval record. The two lists differ in dates and granularity. An SPDX identifier alone establishes no approval. The six publication and data choices and two service-related choices are separate from the OSI count. The guide covers the OSI snapshot plus the stated additions. The wider SPDX list also includes other licenses outside this scope.

## Matching rules

1. Retain each OSI entry with its own record URL. Normalize `NOKIA` to `Nokia`. Where the OSI feed lacks an SPDX identifier, use local keys `LicenseRef-LANL-BSD-3`, `LicenseRef-CVW` and `LicenseRef-JabberPL`. These are catalog labels. For eCos and wxWindows the guide keeps historical identifiers to help locate existing notices. Check the modern SPDX expression and applicable exception before writing a new notice.
2. Index each GNU base version under its explicit `-only` choice to avoid an extra row for the deprecated bare version. A bare version in an existing project does not by itself settle permission to upgrade. Read the project's grant. With an explicit `-or-later` grant, recipients may choose a later version published by the FSF. The comparison summarizes the named starting version.
3. Start with the 141 SPDX records where `isOsiApproved` is true and `isDeprecatedLicenseId` is false. Remove the 118 matches already represented in OSI after normalization. The 23 remaining choices include the six later-version options for GPL 2 and 3, LGPL 2, 2.1 and 3, and AGPL 3. GPL 1 remains available under the superseded OSI record. This snapshot has no positive SPDX OSI flag for its later-version option.
4. Add six content and data choices, two source-available options for production or services, and ARL. Verify that every identifier and every linked source is unique. Update the tree only after considering whether a new choice is suitable for a new project.

## Reading the fields

`origin` records why a choice is present. `status` is an editorial grouping. It reflects OSI keywords for superseded, retired, legacy, non-reusable and special-purpose records where available. Current means an entry has none of those flags in the snapshot. It conveys no endorsement or recommendation. Variant and Legacy help distinguish the additional SPDX records. Project-specific also covers the ALGLIB manual.

`family` groups related obligations for navigation. Network copyleft includes differing triggers such as offering remote functionality, external deployment and broader operation. The `network` field describes the trigger to check. For example, AGPL §13 concerns users interacting remotely with a modified version. ARL instead asks whether a provider or integrated affiliate meets the eligibility conditions. A service can also deliver code such as browser scripts, which calls for a separate distribution review.

`commercial` addresses commercial use and selected limits on charges. `source` and `distribution` highlight source, notice and reciprocity conditions. `patent` summarizes express terms. Absence of an express grant leaves any implied rights and third-party patents for separate analysis. These summaries support shortlisting. Read the controlling terms, notices and exceptions before adoption. The table does not determine compatibility or issue legal findings.

## Snapshot integrity

SHA-256 values cover the original response bytes and the project's English plain text. A live directory may change after this snapshot.

```text
c1ece171021f9e5612345bf4bba0eaf14f6c1e6a7812fa7169d66b2cd1dd0166  opensource.org/api/license
001f86240a9eee4fef6fb92911d8daafc3811b24a62859be325d83a8b06de99e  spdx.org/licenses/licenses.json
371e104d406db6beb3c239f7fb1a78a236c6f11ebc29c1e89ba49f2962bf8f9b  content/ARL-1.0.txt
```
