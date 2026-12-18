# Clinton Daily Diary

[Browse the archive](https://therealjameswilson.github.io/clinton-daily-diary/) · [Download the smaller ZIP](https://github.com/therealjameswilson/clinton-daily-diary/releases/download/v1.2/Clinton-Daily-Diary.zip) · [Source notes CSV](provenance.csv)

A research aid for compilers of *Foreign Relations of the United States*. Browse by month or search names, phrases, catalog identifiers and dates. Every diary entry has a permanent link, a copyable source note and a PDF with a final provenance sheet. For example, [January 20, 1993](https://therealjameswilson.github.io/clinton-daily-diary/#1993-01-20) has four scan pages followed by the source note.

## Find a passage

Open a keyword result to jump to the first match. The yellow marks follow the text as you zoom. Use the arrows beside the match count to visit each occurrence across pages. [Try “Yeltsin” on January 23, 1993](https://therealjameswilson.github.io/clinton-daily-diary/#1993-01-23?q=Yeltsin). The reader uses OCR from the diary and appendix pages. Matches in the entry details are labeled separately. Downloaded PDFs and copied source notes remain unmarked.

## Coverage

The [National Archives Catalog release](https://catalog.archives.gov/search?collectionIdentifier=WJC%2A&page=1&q=%222013-0549-F%22&sort=naId%3Aasc) comprises 153 folders of [Ellen McCathran’s files](https://www.clintonlibrary.gov/research/archives/finding-aids/presidential-diarist-ellen-mccathran). The index covers 2,898 calendar dates from January 20, 1993 through December 26, 2000.

| Material | Dates |
| --- | ---: |
| Diary entries | 2,506 |
| Handwritten no-records slips | 34 |
| Individual FOIA markers | 4 |
| Date conflicts | 2 |
| No separate scan in this release | 352 |

Use **Show gaps and markers** for a complete calendar. The December 23, 1997 slip appears to read November 23. The January 22, 2000 file repeats diary pages dated January 22, 1999. Both are flagged in the index. Related catalog links are leads to other releases.

## Editorial method

The index uses the printed daily headers, appendices and individual withdrawal markers to group scans. Folder-level covers, inventories and summary sheets remain in the linked originals. The downloadable extracts preserve the original scan images and machine-read text. Each added sheet gives an archival source note, original page numbers, a catalog record and any editorial caution. Machine readings can contain errors. Check the original for redaction, handling and classification markings before quoting or publishing.

The CSV includes SHA-256 checksums for source folders and daily PDFs. The note follows the Clinton Library source-note convention, keeping the FOIA number, catalog URL and scan locators separate. Possible copyright restrictions are identified in NARA’s records.

## Closed-system edition

[Download the complete transfer ZIP](https://github.com/therealjameswilson/clinton-daily-diary/releases/download/v1.2/Clinton-Daily-Diary-Closed-System.zip) · [SHA-256](https://github.com/therealjameswilson/clinton-daily-diary/releases/download/v1.2/Clinton-Daily-Diary-Closed-System.zip.sha256) · [Start here](reconstruction/START-HERE.txt) · [Optional ChatGPT 5.4 prompt](reconstruction/CHATGPT-5.4.txt)

Transfer this single ZIP and extract it into a fresh folder. **index.html** includes its searchable data, code and artwork. **BROWSE.html** lists all dates and copyable notes with ordinary local PDF links and no JavaScript. The kit includes the 153 original folder scans in addition to all dated PDFs. **CHECK.html** can check the extracted files locally in supported browsers. Neither Python nor AI is needed to use the archive.

To reconstruct the exact release, keep the ZIP, or retain **originals/**, **recovery/** and **SHA256SUMS.txt**. With Python 3.8+ and only its standard library, run the following from the extracted directory. The second command requires a new destination and checks the result against the original manifest.

```sh
python3 recovery/reconstruct.py verify
python3 recovery/reconstruct.py rebuild ../Diary-Restored
```

The [format guide](reconstruction/FORMAT.txt) describes preservation of source image streams, dates, flags and PDF annotations. The full kit is a release asset. A source checkout contains the published site and packager. To make another kit from the released material, supply the unmodified 153 PDFs in a single directory and use a new output path outside the checkout.

```sh
python3 reconstruction/prepare.py ../originals ../Clinton-Daily-Diary-Closed-System
```

## Smaller offline edition

Extract the ZIP and open **index.html** in a browser with JavaScript enabled. Copy the entire directory to transfer it. The site, search, CSV and dated PDFs work locally. External source links require a connection. If local PDF previews are disabled, open the corresponding file in the year directory under **pdf**.

The project is static HTML, CSS and JavaScript. Both viewers use [PDF.js](https://mozilla.github.io/pdf.js/) under its [Apache 2.0 license](pdfjs-license.txt). The header is an AI illustration created for this project. This independent guide is unaffiliated with the Department of State and NARA.
