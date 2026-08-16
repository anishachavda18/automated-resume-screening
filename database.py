import pymysql

def get_connection():
    connection = pymysql.connect(
        host = "localhost",
        user = "root",
        password= "",
        database="automated_resume_screening",
        cursorclass=pymysql.cursors.DictCursor
    )
    return connection