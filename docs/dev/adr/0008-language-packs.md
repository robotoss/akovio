# 0008. Language packs and where they come from

**Accepted** · 2027-01-01 · owner decisions D-10, D-13, D-15 and D-17 · requirements R07, R10, R12

## Context

Every language may have a different best model and a different best voice. The app should contain engines only. The owner prefers downloads through the stores, wants a full copy on GitHub so the source can be changed later, and wants to support as many phones as possible. Apple-hosted packs need iOS 26, so stores alone are not enough.

## Options

| Option | For | Against |
|---|---|---|
| Stores only | Free hosting, resumable downloads | Old iPhones get nothing; tied to two vendors |
| GitHub only | One path for both platforms, no store SDK | No store updates; each file under 2 GiB; GitHub sees the IP address |
| **GitHub as the master copy, stores as the main route** | Works on old phones, source can be switched | Two routes to test |

## Decision

- The app contains **engines, no models**. Recognition, translation and voice packs are downloaded for the chosen languages. The total may grow to many gigabytes if someone installs everything.
- Each language gets **its own best voice**, chosen by blind listening. One multilingual voice is not required.
- **GitHub Releases** holds the master copy of every pack with a signed manifest and hashes. The same files are uploaded to the stores.
- **Route:** Apple-hosted packs on iOS 26 and later; direct download from GitHub on older iOS; Google Play packs on Android if the S1 test passes, otherwise GitHub. Open Android builds use GitHub only.
- The app knows a pack by ID and hash, not by address. Changing the source needs no change in the engines.
- **Target phones:** iOS 17 and later, Android 10 and later. The final floor is set after S1 measurements. Before a download the app checks memory and speed and says honestly if the phone is too slow.
- **Licenses:** free licenses and, because the project earns nothing, non-commercial ones too. A non-commercial pack is separate, carries its own license and is marked in the manifest. GPL code is not linked into the app.

## Consequences

- Privacy text must say that Google Play receives device metadata and the app version when it delivers packs, and that GitHub sees the IP address. This is a narrow exception to “no SDK that sends usage data” and covers pack delivery only.
- Anyone who builds a paid product from our code must replace non-commercial packs.
- Donations would blur “non-commercial”. None are planned; adding them needs a license check first.
- Packs are never stored in git, only manifests and hashes.
- It must be legal to host each pack on GitHub: a model whose license forbids redistribution is ruled out.

- A free project is not automatically “non-commercial”: the [license](https://creativecommons.org/licenses/by-nc/4.0/legalcode.en) looks at how the work is used and forbids extra terms or locks. Each non-commercial pack is reviewed separately before it is offered.
- OpenRAIL models (Supertonic) oblige us to [pass their use restrictions on](https://huggingface.co/spaces/bigscience/license/raw/main/index.html) as binding terms and ship the license text.
- GitHub [does not limit](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) release size or traffic, but a file must be under 2 GiB, so larger packs are split.

## Revisit when

If Google Play rejects the delivery path, GitHub changes its rules, or the project starts to receive money.
