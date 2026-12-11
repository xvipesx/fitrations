import { useState } from "react"
import api from "../api.js"



function DisplaySettings ( {onJournalClear} ) {
   
    // Variables and file handling specifically for the Database Restore function
    const [selectedDBRestoreFile, setSelectedDBRestoreFile] = useState(null);
    const onFileChange = (event) => {
		setSelectedDBRestoreFile(event.target.files[0]);
        console.log(event.target.files[0]) // TEMP DEV: Accurately posts the information of the selected file into the web console
	    };

/*
Database Backup
Process function allowing the user to backup their database. The database is stored locally within the container
but also downloaded to the user in the form of a zip file. 
*/
    const handleDBBackup = async () => {
        try {
            // First: Send a request to the backend API ensuring that the responseType is set to blob
            const response = await api.get(
                '/backup_db', 
                {responseType: "blob"}
            )

            // Second: Extract the filename from the content disposition
            // If the filename cannot be determined, set default as just FitRationsDB.zip
            const disposition = response.headers['content-disposition'];
            console.log(disposition)
            let fileName = 'FitRationsDB.zip';
            if (disposition) {
                const match = /filename="?([^"]+)"?/.exec(disposition);
                if (match) fileName = match[1];
            }

            // Third: Create the file's URL and trigger the download
            const url = URL.createObjectURL(new Blob([response.data]));
            const a = document.createElement('a');
            a.href = url;
            a.download = fileName;
            document.body.appendChild(a);
            a.click();

            // Fourth: Finalize the process by tidying up the loose ends
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }
        catch (error) {
            console.error('Failed to download the database:', error)
        }
    }
/*
Database Restore
Requests the user to select a backup database file as a zip. The file is then uploaded, checked for integrity
including the appropriate tables and data, and then placed as the current database file.
*/
    const handleDBRestore = async () => {
        try {
            // 'file' description used to identify object to backend API
            const formData = new FormData();
             formData.append(
                 "file", 
                 selectedDBRestoreFile,
                 selectedDBRestoreFile.name
             );
            const response = await api.post('/restore_db', formData)
            return(response)
        }
        catch (error) {
            console.error('Failed to upload the backup:', error)
        }
    }
/* 
Clear the Journal
Reach out to the journal clear API that clears the entire journal on request. 
This isn't just a day clear, but the whole thing.
*/
    const handleJournalClear = async () => {
        try {
            const response = await api.delete('/clear_journal')
            onJournalClear()
            return(response)
        }
        catch (error) {
            console.error("Failed to delete journal entry:", error)
        }
    }
/* 
Clear the Database
Reach out to the database clear API that clears the entire database on request.
*/
    const handleDBClear = async () => {
        try {
            const response = await api.delete('/clear_foods')
            return(response)
    }
        catch (error) {
            console.error('Failed to clear the entire food database:', error)
        }
    }

    return (
    <div className="container-shell">
        <h2>Settings</h2>
        <hr/>
        <div className="container-section">
            <p><b>Database Backup</b></p>
            <p className="hint">Download a copy of your database and save it locally.</p>
            <br/>
            <button type="button" className="button-add" onClick={() => handleDBBackup()}>Backup Database</button>
        </div>
        <hr/>
        <div className="container-section">
            <p><b>Database Restore</b></p>
            <p className="hint">Restore a backup database file by selecting the zip file backup you wish to restore and clicking 'Restore Database' below.</p>
            <br/>
            <input className="hint" type="file" accept=".zip" onChange={onFileChange}></input>
            <br/>
            <br/>
            <button type="button" className="button-add" onClick={() => handleDBRestore()}>Restore Database</button>
        </div>
        <hr/>
        <div className="container-section">
            <p><b>Journal Clear</b></p>
            <p className="hint">Reset your journal and delete all entries. Please be sure you wish to do this as there is no way to revert the clear. <b>This cannot be undone!</b></p>
            <br/>
            <button type="button" className="button-delete" onClick={() => handleJournalClear()}>Clear Journal</button>
        </div>
        <hr/>
        <div className="container-section">
            <p><b>Database Clear</b></p>
            <p className="hint">Reset the entire database to a clean slate. Please be sure you wish to do this as there is no way to revert the clear. <b>This cannot be undone!</b></p>
            <br/>
            <button type='button' className="button-delete" onClick={() => handleDBClear()}>Clear Database</button>
        </div>
    </div>
    )

}


export default DisplaySettings