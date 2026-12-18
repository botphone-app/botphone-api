# Contributing

Thanks for helping. Small, focused pull requests are easiest to review. Open an issue first for anything large.

## What lives here

`schemas/` holds files that are **generated from the Bot Phone server** and copied here. Please do not edit them in a pull
request: changes there come only from the server, and a pull request that changes them will not be merged. The
`SYNC.json` check catches accidental edits and incomplete copies, but it is not proof that the files match the server. If
a tool description or schema is wrong or unclear, open an issue that says which tool or route and what is wrong, and we
will fix it at the source. Pull requests are welcome for the scripts, tests, the generated `docs/TOOLS.md` tooling, the
README and CI.

## Developer Certificate of Origin (DCO)

Every commit must be signed off to say you have the right to submit it under this project's licence (Apache-2.0).
There is no CLA. Add the sign-off with `git commit -s`, which appends a line like:

    Signed-off-by: Your Name <you@example.com>

Use your real name and an email you can be reached at. By signing off you agree to the
[Developer Certificate of Origin 1.1](https://developercertificate.org/):

> By making a contribution to this project, I certify that:
>
> (a) The contribution was created in whole or in part by me and I have the right to submit it under the open source
> license indicated in the file; or
>
> (b) The contribution is based upon previous work that, to the best of my knowledge, is covered under an appropriate
> open source license and I have the right under that license to submit that work with modifications, whether created
> in whole or in part by me, under the same open source license (unless I am permitted to submit under a different
> license), as indicated in the file; or
>
> (c) The contribution was provided directly to me by some other person who certified (a), (b) or (c) and I have not
> modified it.
>
> (d) I understand and agree that this project and the contribution are public and that a record of the contribution
> (including all personal information I submit with it, including my sign-off) is maintained indefinitely and may be
> redistributed consistent with this project or the open source license(s) involved.

A pull request with unsigned commits will be asked to add the sign-off (`git rebase --signoff main`, then push).

## Before you open a pull request

- `python3 scripts/check_schemas.py && python3 -m unittest discover -s tests` passes.
- No secrets, real names, personal addresses or phone-specific data in code, tests or fixtures. Use placeholders such as
  `https://bots.example.org` and `203.0.113.5`.
- Security problems go to the address in [SECURITY.md](SECURITY.md), not in a public issue.
