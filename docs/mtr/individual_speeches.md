# Individual speeches (A2–B1 English)

## Daniyal Adilbekuly

My planned part is the database and backend. The prototype stores notes in PostgreSQL. Each note has chunks and vectors. We use PostgreSQL full-text search with Russian configuration, cosine similarity for dense search and RRF to combine ranks. The create and update operations save the note and its chunks in one transaction. I can show the search and comparison endpoints, and explain how a failed update keeps the previous version.

## Daniyal Tapishev

My planned part is local embeddings and the user interface. We use Sentence Transformers on the CPU. The model converts text into 384 numbers. We split long text into overlapping chunks. The React interface lets a user search, choose a method, see three result lists and open the original note. I can explain why the English model is only our pilot baseline and why we need to test multilingual models later.

## Marat Yerkanat

My planned part is the dataset and evaluation. The synthetic pilot has 120 notes and 60 queries. We checked the file hashes, labels and split. We use only 20 development queries now. Precision tells us how many results are relevant, recall tells us how many relevant notes we find, and MRR measures the first relevant result. Our labels are provisional. I can show the real benchmark output and explain why we cannot make final research conclusions.

Each speaker must personally review and rehearse the code; planned roles do not establish authorship of MTR changes.
