# Colorado PUC E-Filings site reference

Everything below was tested on December 21, 2026 with plain HTTP requests and a browser User-Agent from the EC2 dev
server (no cookies, no login). The proceedings used were 23AL-0243E, 24AL-0275E, 24AL-0377E, 25A-0044EG, 25AL-0494E,
26AL-0232E, 26AL-0261E, 23A-0392EG, 23A-0633G and 26A-0263EG.

## URL patterns

Base: `https://www.dora.state.co.us/pls/efi/`

| What                | URL                                                      | Notes                                                                                            |
| ------------------- | -------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| Proceeding (docket) | `EFI.Show_Docket?p_session_id=&p_docket_id=<number>`     | Header fields (name, open date, status) and a grid with one row per document title               |
| Filing              | `EFI.Show_Filing?p_session_id=&p_fil=G_<n>`              | The documents in one filing: title, type, original file name, confidentiality, size, document id |
| Decision            | `EFI_Search_UI.Show_Decision?p_dec=<n>&p_session_id=`    | Number, title, mailed date, type, description (often the ordering paragraphs), document id       |
| Document download   | `efi.show_document?p_dms_document_id=<id>&p_session_id=` | The file itself. Use this as `source_url`                                                        |

The proceeding number in the URL is written as the Commission writes it (`26AL-0232E`). An unknown number returns an
empty page with HTTP 200, not an error; the script warns when it sees that.

Other Colorado sources the script does not cover:

- Bills: `https://leg.colorado.gov/bills/sb24-214` (bill page), with signed acts, introduced versions and fiscal
  notes linked as PDFs under `leg.colorado.gov/sites/default/files/`. The bill page itself is rendered by script;
  the PDF links work with plain HTTP.
- Statutes: the Office of Legislative Legal Services publishes each title of the Colorado Revised Statutes as one
  PDF (Title 40, Utilities: `https://olls.info/crs/crs2026-title-40.pdf`, 835 pages). The source note after a
  section gives its session law citation and effective date.
- Tariffs in effect: the utility's own site. The E-Filings copy of a tariff sheet is the one filed with an advice
  letter, which is what a citation needs.

## The proceeding page

The grid sits between the elements with ids `gridTabArea` and `treeTabArea`. Each row has: title (a link to a
filing, `p_fil=G_…`, or to a decision, `p_dec=…`), submitted date, document type, filing party and
confidentiality. One filing can produce many rows (testimony plus each attachment), all linking to the same filing
id. A rate case has 700 to 3,000 rows and the page takes 30 to 60 seconds; cache the `--json` output if you will
query it more than once.

Document types worth filtering on: `Decision`, `Attachment To Decision`, `Advice Letter`, `Tariff`, `Testimony`,
`Exhibit`, `Executable Attachment`, `Motion`, `Objection/Protest`, `Settlement Agreement`, `Statement of Position`,
`Public Comment`, `Transcripts`, `Notice`. `--type` is a regex, so `--type Transcript` matches.

## Quirks

- **Workbooks are served as PDF prints.** The server converts each spreadsheet to a PDF (the PDF's producer is
  "Neevia Document Converter Pro", it has no embedded file, and no parameter or Accept header changes the answer).
  A row typed "Executable Attachment" lists an `.xlsx` original name, and the
  download is a PDF of every sheet (document 1069044: listed as `.xlsx`, 530 KB, served as a 118-page PDF; document
  1032475: a 4,661-page, 50 MB PDF). Formulas and tab names are lost. Native files go only to the parties.
- **The file name the server sends is cut at the first period**, so `Hearing Exhibit 101, Direct Testimony of Michael
  J. Harrington.pdf` arrives as `Hearing_Exhibit_101_Direct_Testimony_of_Michael_J.pdf`. The script prefixes the
  document id, which keeps names unique.
- **Every downloaded PDF is stamped** with a rotated "Colorado PUC E-Filings System" mark on page 1, so file sizes
  and hashes differ from the party's original. Extracts leave the stamp out.
- **Party names.** Trial Staff lists as "Colorado Public Utilities Commission". Joint filers list under one member
  or as "Unknown". Read the document's cover for who filed it.
- **Confidential documents** are listed in a filing with no document id. "Highly confidential" versions of rate
  design and load study workbooks are common; the public version, when there is one, has "Public" in its title.
- **Transcripts** list with type "Transcripts", and their titles link straight to the document
  (`efi_p2_v2_demo.show_document?p_dms_document_id=<id>`, which serves the same file as `efi.show_document`), with no
  filing page. `docket` prints such a row as `doc:<id>`; pass the id to `fetch`. Some are attached to a later
  filing instead (the December 9, 2024 hearing transcript in 24AL-0275E is document 1054384). Confidential and
  highly confidential sessions list with no link (`no-public-file`); a hearing day can be withheld whole, as
  December 5, 2024 is in 24AL-0275E, where only "Highly Confidential Transcripts" is listed for the evidentiary
  session.
- **Dates.** A decision's listing date is its mailed (issued) date; the PDF's cover also prints an adopted date,
  which is earlier. Revised testimony ("Rev. 1") keeps the original date on its cover; the listing date is the date
  the revision was filed.
- **Decision numbers can disagree.** The listing calls document 1025893 "C24-0581-I" and the PDF prints
  "C24-0580-I". Cite the listing number and note the printed one.
- **Docket numbers on the documents are often blank.** Filings made with the advice letter that opens a proceeding
  print "26AL-____E", because the number is assigned afterwards. Take the number from the listing.
- **Compliance filings** made after a final decision usually get a new advice letter and a new proceeding number,
  and are also listed under the original proceeding.
- **Image-only pages.** Some testimony embeds tables and charts as images, so a text search of the PDF misses them.
- **Hearing exhibit numbers** are assigned per case in the interim decision on procedures; do not assume a party
  keeps its block from one case to the next.

## How a rate case moves, in the listing's terms

1. Utility files an **advice letter** with tariff sheets and direct testimony (Hearing Exhibits 100 and up).
2. Trial Staff, the Office of the Utility Consumer Advocate or others file a **protest**.
3. The Commission issues a decision **suspending** the tariffs and setting a hearing and an intervention deadline.
   With no suspension, the tariffs take effect on their proposed date and the status reads "Effective".
4. An interim decision (`-I`) names the parties; another sets the **procedural schedule**.
5. **Answer testimony** (Staff and interveners), then **rebuttal** (utility) and **cross-answer** (interveners
   replying to each other).
6. A **settlement agreement** with settlement testimony, or an evidentiary hearing, then **statements of position**.
7. The Commission's decision (no `-I`), applications for **rehearing, reargument or reconsideration**, the decision
   on those, and the compliance advice letter.

Xcel (Public Service Company of Colorado) files electric rate cases in two phases: Phase I sets the revenue
requirement and Phase II the class cost allocation and rate design. Black Hills Colorado Electric does both in one
case.
