# 📚 Bookshelf

Search any subject or genre and compare the books readers love most.
Built with Python, pandas, HTML and CSS. No account, no API key.

## Website:- https://bookshelf-explorer-three.vercel.app/

# Home screen <img width="1100" height="400" alt="home" src="https://github.com/user-attachments/assets/95b01748-339b-4728-8889-af31d3ac0f2f" />


## Features

- Search by subject or genre, or pick a topic in one click
- Compare the standouts: most popular, best rated, most ratings and newest
- See each book's cover, author, first publish year and reader rating
- Sort by popularity, rating, number of ratings or year
- Check the price on Amazon India or Amazon US

## Results

# Search results <img width="1100" height="760" alt="results" src="https://github.com/user-attachments/assets/5383b421-6e7e-4d47-a2ee-302a88315189" />


*Layout preview using made-up sample books.*

<p><img width="390" height="720" alt="mobile" src="https://github.com/user-attachments/assets/9f4bf808-43bd-4981-bc3e-064a05730891" />
</p>

## Getting started

You need Python 3.9 or newer.

```bash
git clone https://github.com/YOUR-USERNAME/bookshelf.git
cd bookshelf
pip install -r requirements.txt
python app.py
```

The app opens in your browser at http://localhost:8000. On Windows you can double-click `start.bat` after installing the requirements. Press `Ctrl+C` to stop.

## How it works

1. `app.py` asks the [Open Library](https://openlibrary.org/developers/api) search API for books on your subject.
2. pandas cleans the results and compares them.
3. The results are placed into `template.html` and styled by `style.css`.

"Best rated" weighs the star rating against the number of ratings, so a book with very few ratings does not easily take the top spot.

## Project structure

```
bookshelf/
├── app.py             # server, search and comparison
├── template.html      # page layout
├── style.css          # design
├── requirements.txt
├── start.bat          # Windows shortcut
├── screenshots/
└── LICENSE
```

## Limitations

- Popularity comes from Open Library readers' shelves, not Amazon sales rank.
- Ratings are from Open Library readers, and some books have none.
- Prices are not shown in the app; the button opens an Amazon search.
- It is designed to run on your own computer, not as a public web server.

## Contributing

Issues and pull requests are welcome.

## License

[MIT License]

Copyright (c) 2026 Advik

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


## Author
**Advik Pandey**
