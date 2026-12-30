# A Sky Full of GPUs

![Five small computer chips stargaze under a spiral of stars, one for each GPU](docs/art/hero.svg)

An illustrated book for beginners about the 30 American universities with the most modern AI GPUs, two professors from each, and two top papers of each professor: 120 papers, one picture page each, in plain words.

- **Read it online:** https://ehzawad.github.io/a-sky-full-of-gpus/
- **Print edition:** [PDF, 214 pages](docs/a-sky-full-of-gpus.pdf)

The folder [`docs`](docs) holds the whole site. To run it yourself: `python3 -m http.server -d docs`.

Every picture is a vector drawing, so it stays sharp at any size. In the picture that opens each chapter, one star is one GPU.

## The ranking

Installed by December 2026. The last count leaves out the H100, and the GH200, which holds an H100 chip.

| # | University | All modern GPUs | H200, B200, B300 | Professors |
|--:|---|--:|--:|---|
| 1 | University of Texas at Austin | 4,800 | 4,072 | Peter Stone, Qiang Liu |
| 2 | Massachusetts Institute of Technology | 1,263 | 465 | Kaiming He, Regina Barzilay |
| 3 | Harvard University | 1,060 | 528 | Yilun Du, Faisal Mahmood |
| 4 | Texas A&M University | 793 | 762 | Shuiwang Ji, Wenping Wang |
| 5 | Princeton University | 751 | 312 | Karthik Narasimhan, Peter Henderson |
| 6 | Stanford University | 750 | 250 | Chelsea Finn, Christopher Ré |
| 7 | University of Illinois Urbana-Champaign | 708 | 72 | R. Srikant, Lingming Zhang |
| 8 | Johns Hopkins University | 626 | 432 | Sanjeev Khudanpur, Axel Krieger |
| 9 | New York University | 592 | 400 | Yann LeCun, Eric Karl Oermann |
| 10 | Georgia Institute of Technology | 569 | 372 | Animesh Garg, Santosh Vempala |
| 11 | University of Florida | 520 | 520 | Yonghui Wu, Md Jahidul Islam |
| 12 | University of Utah | 406 | 392 | Vivek Srikumar, Kenneth Marino |
| 13 | Yale University | 368 | 240 | Arman Cohan, Rex Ying |
| 14 | Indiana University | 360 | 0 | Spyridon Bakas, Filippo Menczer |
| 15 | Purdue University | 268 | 0 | Kaushik Roy, Ming Yin |
| 16 | University of Washington | 256 | 256 | Su-In Lee, David Baker |
| 17 | University of Pennsylvania | 248 | 248 | Eric Wong, Antonio Loquercio |
| 18 | University of Chicago | 228 | 98 | Ari Holtzman, Tian Li |
| 19 | University of California, San Diego | 168 | 8 | Julian McAuley, Shlomo Dubnov |
| 20 | Rochester Institute of Technology | 128 | 0 | Pengfei Li, Matthew Wright |
| 21 | University of Virginia | 117 | 72 | Tom Hartvigsen, Zezhou Cheng |
| 22 | Carnegie Mellon University | 116 | 12 | Jun-Yan Zhu, Shinji Watanabe |
| 23 | Northwestern University | 116 | 0 | Han Liu, Sam Kriegman |
| 24 | University of Vermont | 112 | 104 | Josh Bongard, Chris Danforth |
| 25 | Clemson University | 112 | 50 | Siyu Huang, Bart P. Knijnenburg |
| 26 | University of Wyoming | 108 | 0 | Benjamin Koger, Vinit Katariya |
| 27 | Virginia Tech | 96 | 88 | Tu Vu, Pinar Yanardag |
| 28 | University of Wisconsin-Madison | 96 | 80 | Yong Jae Lee, Junjie Hu |
| 29 | Cornell University | 96 | 46 | Kilian Q. Weinberger, Vitaly Shmatikov |
| 30 | University of Central Florida | 90 | 0 | Mubarak Shah, Yuzhang Shang |

## How to read the numbers

- The counts come from public pages and are minimums. Several universities, such as Michigan, USC, Vanderbilt and UCLA, publish no full count.
- National machines that a university runs are counted. Rented cloud GPUs and shared consortium machines are not.
- "Top paper" means most cited in OpenAlex on December 29, 2026. It does not mean best.
- The book was written, drawn and checked by AI agents. No human expert has reviewed it. Each page links to its paper. None of the people, universities or companies named here took part or approved it.

## What is in here

| Folder | Content |
|---|---|
| `docs` | the PDF and the web edition |
| `art`, `art/src` | the pictures as SVG, and the Python scripts that draw them |
| `data` | the texts of all pages, the counts and their sources |
| `kit` | the drawing kit |
| `build`, `web` | the scripts and styles that make the PDF and the web edition |
| `fonts`, `licenses` | the fonts, and the licenses of fonts and icons |

The scripts expect the project at `/home/user/sky-book`. They need Python 3 with `pikepdf`, `fonttools` and `numpy`, and Node with Playwright.

## License

- **The book** (texts, pictures, data, the PDF and the web pages) is under [Creative Commons Attribution 4.0](LICENSE-CC-BY-4.0). You may share and change it, also commercially, if you give credit, link the license and say what you changed. For example: "A Sky Full of GPUs" by ehzawad, https://github.com/ehzawad/a-sky-full-of-gpus, CC BY 4.0.
- **The code** (the scripts and styles in `build`, `web`, `kit` and `art/src`, and `docs/app.js`) is under the [MIT license](LICENSE-MIT).

These parts belong to others and keep their own terms:

- Fonts: Gabarito and Atkinson Hyperlegible Next (here also in a modified version called Skybook Sans), SIL Open Font License 1.1.
- Some small props in the pictures and in `kit/props.json`: Fluent Emoji by Microsoft, MIT license.
- Short quotes from the papers in `data/papers`: their authors and publishers.

The texts of these font and icon licenses are in [`licenses`](licenses). Names and trademarks of universities, companies and people are not covered.
