"""
Author: Kiona Peni
Date: 12/5/25
"""

from tkinter import *
from html.parser import HTMLParser
from urllib.request import urlopen
from collections import Counter
import string
import sqlite3

# connect to our data base
con = sqlite3.connect('books.db')
cur = con.cursor()

# create our table if it doesn't exist
cur.execute("""CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            word TEXT,
            count INT)""")


# first we're going to start off by creating a list of words not to count so that when we make our frequency algorithm we can exclude those letters

words_not_to_count = [
    'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an',
    'and', 'any', 'anyone', 'anywhere', 'are', 'as', 'at',
    'be', 'because', 'been', 'before', 'being', 'below', 'between', 'both',
    'but', 'by',
    'can', 'could',
    'did', 'do', 'does', 'doing', 'down', 'during',
    'each',
    'few', 'for', 'from', 'further',
    'had', 'has', 'have', 'having', 'he', 'her', 'here', 'hers', 'herself',
    'him', 'himself', 'his', 'how',
    'i', 'if', 'in', 'into', 'is', 'it', 'its', 'itself',
    'just',
    'like',
    'me', 'more', 'most', 'my', 'myself', 'much',
    'no', 'nor', 'not', 'now', 'never',
    'of', 'off', 'on', 'once', 'one', 'only', 'or', 'other', 'our', 'ours',
    'ourselves', 'out', 'over', 'own',
    'same', 'she', 'should', 'so', 'some', 'such', 'says', 'said', 
    'than', 'that', 'the', 'their', 'theirs', 'them', 'themselves', 'then',
    'there', 'these', 'they', 'this', 'those', 'through', 'to', 'too',
    'under', 'until', 'up',
    'very',
    'was', 'we', 'were', 'what', 'when', 'where', 'which', 'while', 'who',
    'whom', 'why', 'will', 'with', 'would',
    'you', 'your', 'yours', 'yourself', 'yourselves'
]

class LinkParser(HTMLParser):
    """
    A subclass of HTMLParser that collects all text data
    from a project gutenberg ebook and records information
    such as the title of the book and the 10 most frequent words
    """

    def __init__(self):
        """This is the constructor of the class, it uses the inhereted
        constructor from the HTMLParser class and adds instance variables
        like the booleans that tell our handle_data function when and when
        not to record and the list _words which contains all the words in
        the ebook in a list and the title which holds the title of the ebook
        """
        super().__init__()
        self.record_title = False
        self.record_text = False
        self._words = []
        self.title = ''

    def handle_starttag(self, tag, attrs):
        """
        checks for the beginningof h1 tag and/or p tag
        """
        if tag == 'h1': # there is is only one h1 tag in project gutenberg websites and it always contains the title of the ebook
            self.record_title = True # tell handler to start recording the title
        if tag == 'p': # always used in the html ebook to indicate book text especially pertaining to the story
            self.record_text = True # tell handler to start recording text
        

    def handle_endtag(self, tag):
        """
        checks for the end of the h1 and/or p tag
        """
        if tag == 'h1':
            self.record_title = False # tell handler to stop recording title
        if tag == 'p':
            self.record_text = False # tell handler to stop recording text until the next paragraph
    

    def handle_data(self, data):
        """
        handles the data in order to record the title of the book
        and all of the text inside the ebook
        """
        if self.record_title:
            self.title = data.strip() # set the title and strip any excess whitespace on the ends


        if self.record_text:
            for word in data.split(): # split data into a list
                word = word.strip(string.punctuation) # get rid of punctuation at the end so that our conditional doesn't count out any words with grammatical punctuation
                if word.isalpha() and word.lower() not in words_not_to_count: # check if the string is actually an alphabetical word and checks if the word is in our list of words not to count
                    self._words.append(word.lower()) # add the word to our list of words if it fits the qualifications
            
        return self._words

    def frequency(self):
        """
        counts the frequency of words and returns a list of tuples
        of those words and their count
        """

        word_counts = Counter(self._words) # use counter to make a dictionary of words and their frequencies
        sorted_counts = sorted(word_counts.items(), key=lambda item: item[1], reverse=True) # sort them in descending order
        most_frequent_words = [] # make a list for the 10 most frequent words
        

        for word, count in sorted_counts[:10]:
                most_frequent_words.append((word, count)) # add the 10 most frequent words and frequencies to our list as a tuple
 
    

        return most_frequent_words
    
    def get_title(self):
        """
        returns the title of the ebook
        """
        return self.title


def display_frequencies(title):
    """
    This is a helper function that takes the title of the
    book and looks inside our SQL database and returns the
    displays the 10 most common words in output
    """
    output.delete(1.0, END) # clear output
    cur.execute("SELECT 1 FROM books WHERE title = ?", (title,)) # check if the book exists in the database
    result = cur.fetchone()
    try:
        if result is not None: # if it exists get all the most common words and display them on the screen
            cur.execute("SELECT word, count FROM books WHERE title = ?", (title,))
            most_common_words = cur.fetchall()
            output.insert(END, "The 10 Most Common Words In This Book Are:\n")
            for word, count in most_common_words:
                output.insert(END, f'{word} appeared {count} times.\n')

        else: # if it doesn't display it doesn't exist
            output.insert(END, "That book does not exist in the database")
    except Exception as e: # if an error occurs display that an error occured
        print(e)
        output.insert(END, "An error has occured")
    


def check_database():
    """
    defines the check_database action which takes the title given in
    the title entry and tries to run the display_frequencies() function
    which
    """
    title = title_entry.get().lower()
    try: 
        display_frequencies(title) 
    except Exception as e: 
        print(e)
        output.delete(1.0, END)
        output.insert("An error has occured")

    

def scrape_ebook():
    """
    defines the scrape_ebook action which takes the url in the url entry
    and scrapes it for the 10 most common words in the ebook given and
    adds them to the SQL database then tries to run the display_frequencies()
    function
    """

    # setting up our LinkParser
    url = url_entry.get()
    try:
        if "gutenberg.org/cache" in url:
            response = urlopen(url) 
            content = response.read()
            html_doc = content.decode().lower() 
            parser = LinkParser()
            parser.feed(html_doc)



            
            frequent_words = parser.frequency() # get the list of the 10 most common words

            cur.execute("SELECT 1 FROM books WHERE title = ?", (parser.get_title(),)) # check if the title exists in data base
            result = cur.fetchone()

            if result is None: # if it does not exist add it to the database
                for word, count in frequent_words:
                    cur.execute("INSERT INTO books (title, word, count) VALUES (?, ?, ?)", (parser.get_title(), word, count))
            
            # no matter what at the we call display_frequencies()
            display_frequencies(parser.get_title())
            
            
            con.commit()
        else:
            output.delete(1.0, END)
            output.insert(END, "That is not a project gutenberg ebook url")
    except Exception as e: 
        print(e)
        output.delete(1.0, END)
        output.insert("An error has occured")
    
        

description_text = """
Hello User, Welcome to the Project Gutenburg Database. Our database
holds the top 10 most frequently occuring words in a book 
from the Project Gutenburg website. If you have the title of a book
and you want to check our database enter the title of the book in the
appropriate text box and we'll check our database to see if we have the
book you are searching for. As we do not have permission to scrape around
on the query page, if we do not have a book you will have to look around
on the Project Gutenberg website yourself and find the html ebook link. 
When you have found that promptly put it in the url text box and we'll 
scrape the ebook and display what we find and add it to our database for the future
"""
    

window = Tk()
window.title("How Many Words In Project Gutenburg Books?")
window.configure(bg="maroon")

description_label = Label(window, text=description_text, bg='teal', fg="black", width=75).grid(row=0, column=0, sticky=W, padx=10, pady=5)

title_label = Label(window, text="Enter Title: ", bg='teal', fg="black").grid(row=1, column=0, sticky=W, padx=10, pady=5)

title_entry = Entry(window, width=50, bg="beige")
title_entry.grid(row=2, column=0, sticky=W, padx=10, pady=10)

Button(window, text="SEARCH", width=15, command=check_database, bg="teal").grid(row=2, column=1, sticky=W, padx=10, pady=5)

url_label = Label(window, text="Enter URL: ", bg='teal', fg="black").grid(row=3, column=0, sticky=W, padx=10, pady=5)

url_entry = Entry(window, width=50, bg="beige")
url_entry.grid(row=4, column=0, sticky=W, padx=10, pady=10)

Button(window, text="ADD TO DATABASE", width=15, command=scrape_ebook, bg="teal").grid(row=4, column=1, sticky=W, padx=10, pady=5)

output = Text(window, width=75, height=15, wrap=WORD, bg="beige")
output.grid(row=6, column=0, columnspan=2, sticky=W, padx=10, pady=10)

window.mainloop()


