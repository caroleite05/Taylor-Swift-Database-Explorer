# Taylor Swift Discography Database

<img width="800" height="450" alt="taylor_swift1" src="https://github.com/user-attachments/assets/930ca198-79ba-49af-8ee6-0d96f6666dde" />


## Database Universe

This database documents the musical work of singer **Taylor Swift**. Its purpose is to represent her songs, albums, tags, the people involved in their creation, and their contributions.

* **Period:** Covers the artist's entire career, from its beginning to her most recent releases.
* **Geographical scope:** Global, considering the worldwide impact of the artist.
* **Estimated records:** 359 song records grouped across multiple albums.

<br>

## Modelling Decisions

### Class Selection

The classes included in the model are:

* **Song**
* **Person**
* **Contribution**
* **Tag**
* **Album**

### Song

**Song** is the central class of the model. It contains attributes such as:

* Title
* Lyrics
* Release date
* URL
* Track number
* Category

### Person

**Person** represents the artists, writers and producers involved in the creation of the songs.

### Contribution

**Contribution** is an intermediate class that relates **Person** to **Song**, indicating the role performed by a person in relation to a particular song.

For example, a person can contribute to a song as an:

* Artist
* Writer
* Producer

This allows the same person to have multiple contributions across different songs, while each song can have several contributors.

### Tag

**Tag** stores the tags used to describe the characteristics of songs, such as:

* Genre
* Language
* Style

### Album

**Album** groups multiple songs and contains information such as the album title and URL. Each album contains a collection of songs from the same artist.

<br>

## Relationships Between Classes

### Song — Album

The relationship between **Song** and **Album** is an aggregation relationship with a cardinality of **many-to-zero-or-more**.

A song may not belong to any album or may belong to one or more albums, while an album can contain multiple songs.

### Person — Song

The relationship between **Person** and **Song** is an associative **many-to-many** relationship, represented by the **Contribution** class.

This class associates a person with a song and identifies the role performed by that person, such as artist, writer or producer.

Therefore:

* A person can contribute to multiple songs.
* A song can have multiple contributors.
* Each contribution identifies the person's role.

### Song — Tag

The relationship between **Song** and **Tag** is an associative **many-to-many** relationship.

A song can have multiple tags, while the same tag can be associated with multiple songs.

<br>

## Python Application

The Python application provides an interactive interface for accessing and exploring the Taylor Swift discography database. The main functionalities implemented in the application are summarized below.

| Functionality           | Description                                                                      | Script Functions                                                    |
| ----------------------- | -------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| **Home Page**           | Provides access to the application's home screen.                                | `go_home`                                                           |
| **View Tables**         | Displays data from selected database tables, with pagination.                    | `load_table_data`, `change_page`, `load_table_details`              |
| **SQL Query Execution** | Allows users to execute SQL queries and view the results with pagination.        | `execute_query_sql_frame`, `load_sql_data`, `change_page_sql`       |
| **Predefined Queries**  | Provides a list of predefined SQL queries organized by difficulty and objective. | `go_to_pre_made_queries`, `load_pre_made_query`                     |
| **SQL Query History**   | Displays previously executed SQL queries.                                        | `query_history_sql`                                                 |
| **Data Visualization**  | Generates charts based on data stored in the database.                           | `show_graph_frame`, `plot_graph`, and Matplotlib graph manipulation |

<br>

## Conclusion

The objective of this project was to create a database for organizing information about songs, albums, people involved in their creation, and tags. The developed model is simple and effective, facilitating the organization and access to the stored data.

Through this project, we consolidated the concepts covered in the **Database course**, from the creation of class diagrams to the implementation of a database and its management using **SQLiteStudio**. The use of SQL and the construction of relationships between tables were essential to ensure the integrity and efficiency of the system.

This project also provided practical experience in using **SQLiteStudio** and allowed us to explore the different stages involved in creating and managing a functional database.

The developed model is prepared for future expansion and the integration of new functionalities, if necessary.

<br>

## References

* Course theoretical and practical lecture slides from the **Database course**.
* CLARK, Madeline R. *Taylor Swift Discography*. GitHub, 2023.
  [Taylor Swift Discography — GitHub](https://github.com/madelinerclark/taylor-swiftdiscography?utm_source=chatgpt.com)


<br>

## Authors 

* **Beatriz Pereira** - *Bioinformatics - FCUP* - [Beapereirax](https://github.com/Beapereirax) 
* **Carolina Leite** - *Bioinformatics - FCUP* - [caroleite05](https://github.com/caroleite05)
* **Inês Santos** - *Bioinformatics - FCUP* - [up202305589](https://github.com/up202305589)
* **Leonor Ribeiro** - *Bioinformatics - FCUP* - [up202305139](https://github.com/up202305139)

<br>

## Link to the course:
This course is part of the **first semester** of the **second year** of the **Bachelor's Degree in Bioinformatics** at **FCUP, ICBAS and FFUP** in the academic year 2024/2025. You can find more information about this course at the following link:

###

[![Link to Course](https://img.shields.io/badge/Link%20to%20Course-blue?style=for-the-badge)](https://sigarra.up.pt/fcup/pt/ucurr_geral.ficha_uc_view?pv_ocorrencia_id=546497) <br>
[![FCUP](https://img.shields.io/badge/FCUP-lightgrey?style=for-the-badge)](https://www.up.pt/fcup/pt/)
[![ICBAS](https://img.shields.io/badge/ICBAS-lightgrey?style=for-the-badge)](https://www.up.pt/icbas/pt/)
[![FFUP](https://img.shields.io/badge/FFUP-lightgrey?style=for-the-badge)](https://sigarra.up.pt/ffup/pt/web_page.Inicial)

###


*Bases de Dados - FCUP - 2024/2025*
