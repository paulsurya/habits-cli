#!/usr/bin/env python3

import click
import sqlite3
from tabulate import tabulate
import random

con = sqlite3.connect("main.db")
cur = con.cursor()
_ = cur.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
    taskID INTEGER NOT NULL PRIMARY KEY,
    taskName TEXT NOT NULL,
    taskDesc TEXT,
    taskPrio INTEGER,
    taskStatus INTEGER check(taskStatus IN (0,1))
    )
""")
stdTableFormat = "rounded_outline"


def genarateID():
    newID = random.randint(1000, 9999)
    _ = cur.execute("""
        SELECT * from tasks
    """)
    rows = cur.fetchall()
    idRow = [r[0] for r in rows]
    if newID not in idRow:
        return newID
    else:
        return genarateID()


def addTask(name: str, description: str, priority: int):
    dataTuple = (genarateID(), name, description, priority, 0)
    _ = cur.execute(
        """
        INSERT INTO tasks
        (taskID,taskName,taskDesc,taskPrio,taskStatus)
        VALUES (?,?,?,?,?);
    """,
        dataTuple,
    )
    con.commit()
    click.echo("Task Recorded 👍")


def removeCompletedTask():
    _ = cur.execute("""
        DELETE FROM tasks WHERE taskStatus = 1;
    """)
    con.commit()
    click.echo("Removed All Completed Tasks 🗑️")


def updateStatus(id: int):
    _ = cur.execute(
        """
        SELECT taskStatus FROM tasks WHERE taskID = (?);
    """,
        (str(id),),
    )
    curStatus = cur.fetchall()
    if curStatus[0] == (1,):
        _ = cur.execute(
            """
            UPDATE tasks SET taskStatus = 1 WHERE taskID = (?);
        """,
            (str(id),),
        )
        con.commit()
        click.echo(f"Changed the status of TaskNo => {id} ✅")
    else:
        _ = cur.execute(
            """
            UPDATE tasks SET taskStatus = 0 WHERE taskID = (?);
        """,
            (
                str(
                    id,
                ),
            ),
        )
        con.commit()
        click.echo(f"Changed the status of TaskNo => {id} ✅")


def displayTask():
    print("\n\nCurrently alloted tasks")
    _ = cur.execute("""
        SELECT * FROM tasks ORDER BY taskPrio DESC;
    """)
    rows = cur.fetchall()
    if len(rows) != 0:
        headers = ["ID", "Name", "Description", "Priority", "Status"]
        displayRow = [
            (row[0], row[1], row[2], row[3], "✓" if row[4] == 1 else "✕")
            for row in rows
        ]
        print(tabulate(displayRow, headers=headers, tablefmt=stdTableFormat), "\n\n\n")
    else:
        print("There is no tasks in the table bruh.... 💀")


@click.command()
@click.option(
    "-m",
    "--mode",
    help="What mode the tracker is in?\n[ Add-task a | Display-task d | Update-task U ]",
)
def cli(mode: str):
    if mode.capitalize() == "A":
        name = input("Entert the task's name: ")
        desc = input("Enter the task's description: ")
        prio = int(input("Enter the task's priority: "))
        addTask(name, desc, prio)
    elif mode.capitalize() == "D":
        displayTask()
    elif mode.capitalize() == "U":
        displayTask()
        idToUpdate = int(input("Enter the tasks id: "))
        updateStatus(idToUpdate)
    elif mode.capitalize() == "R":
        _ = cur.execute("""
            SELECT * FROM tasks WHERE taskStatus = 1;
        """)
        rows = cur.fetchall()
        if len(rows) != 0:
            headers = ["ID", "Name", "Description", "Priority", "Status"]
            displayRow = [(row[0], row[1], row[2], row[3], "✓") for row in rows]
            print("\n\nCurrently completed tasks")
            print(
                tabulate(displayRow, headers=headers, tablefmt=stdTableFormat), "\n\n\n"
            )
            ch = input(
                "Do u want to remove completed tasks from the table[Y/y:yes || N/n:no]: "
            )
            if ch.capitalize() == "Y":
                removeCompletedTask()
            elif ch.capitalize() == "N":
                print("uhhhh... WHY DID U CHANGE TO THIS MODE THEN????")
            else:
                print(f"Dumbass typed '{ch}' LOL. ¯\\_(ツ)_/¯")
        else:
            print("\n\nYou didn't complete shit..... GET TO WORK bro.\n\n")
    else:
        click.echo(f"{mode} is not a valid input pls try again")


if __name__ == "__main__":
    cli()
    con.commit()
    con.close()
