# Third-party provenance — Vidyut

Optional dependency Vidyut 0.4.0, [upstream release](https://github.com/ambuda-org/vidyut/releases/tag/py-0.4.0). Rule witnesses retain classical Sanskrit root and source text from the MIT-licensed upstream data. The upstream implementation code is not copied. Run 12 includes exact copies of two upstream root data tables and a derived enumeration inventory. The additional optional Rust protocol-2 interface pins [revision b93b06f6e82f](https://github.com/ambuda-org/vidyut/tree/b93b06f6e82f3205fa0ab7a3fc648171616a7fe6); the same upstream MIT attribution applies.

Run 12 pinned source paths (relative to vidyut-prakriya; SHA-1 Git blob identities):

- data/dhatupatha.tsv → dhatupatha_042.tsv: ac74fcdde33e69f393859a38f571bccfb77234a5
- data/extra_dhatus.tsv → extra_dhatus_042.tsv: ee8d3dcaf6481792c2cff2d72f2eecf4dbc2ab09
- src/dhatupatha.rs: 2c319074bfacff932f7253eef9d1c1e212eba9d5 (metadata range interpretation)
- src/args/krt.rs: e650d602cfc8a8babb38bd37675626d837d39d81
- src/args/taddhita.rs: 52706ef9f70a2aa6752e05ef89fe7be6c581c644
- src/args/samasa.rs: e268c361c8bf05f9e2ab827dad2328dbcaf2d700
- src/args/tin.rs: ea1851c7781af259f1431f6da495949050ed1bf3
- src/args/dhatu.rs: 8191e61caa34c476a6ccd823973bf43a3938a0ed
- src/args/sup.rs: d8d2ce26e584dbd1eb6b6d7f0d64244b49c37cc6
- src/args/unadi.rs: e17d640d1d4ac61cb9b91735bd6dfc04f48d71b7

The enumeration names are extracted into grammar_inventory_042.json, not a copy of the Rust implementation.

MIT License

Copyright (c) 2022 ambuda.org

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
