import pandas as pd

def clean_universities(data):
    df = pd.DataFrame(data)

    df.drop_duplicates(inplace=True)
    df.fillna("N/A", inplace=True)

    return df


def clean_courses(data):
    df = pd.DataFrame(data)

    df.drop_duplicates(inplace=True)
    df.fillna("N/A", inplace=True)

    return df