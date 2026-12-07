param(
    [Parameter(Mandatory=$true)][string]$InputDocument,
    [Parameter(Mandatory=$true)][string]$OutputPdf,
    [string]$RefreshedDocument = ''
)
$ErrorActionPreference = 'Stop'
$taskWorkspace = [IO.Path]::GetFullPath('C:\PROJELERIM\wildfire-risk-prediction') + '\'
foreach ($taskPath in @($InputDocument, $OutputPdf, $RefreshedDocument)) {
    if ($taskPath -and -not [IO.Path]::GetFullPath($taskPath).StartsWith($taskWorkspace, [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Only explicit workspace documents are supported.'
    }
}
$taskWord = $null
$taskDoc = $null
$taskOwnInstance = $false
try {
    $taskWord = New-Object -ComObject Word.Application
    if ($taskWord.Documents.Count -ne 0) {
        throw 'Existing Word documents detected; they were not changed.'
    }
    $taskOwnInstance = $true
    $taskWord.Visible = $false
    $taskWord.DisplayAlerts = 0
    $taskMissing = [Type]::Missing
    $taskReadOnly = -not [bool]$RefreshedDocument
    $taskDoc = $taskWord.Documents.Open(
        [IO.Path]::GetFullPath($InputDocument), $false, $taskReadOnly, $false,
        $taskMissing, $taskMissing, $false, $taskMissing, $taskMissing,
        $taskMissing, $taskMissing, $false)
    if ($RefreshedDocument) {
        $null = $taskDoc.Fields.Update()
        foreach ($taskToc in $taskDoc.TablesOfContents) { $taskToc.Update() }
        foreach ($taskTof in $taskDoc.TablesOfFigures) { $taskTof.Update() }
        $taskDoc.Repaginate()
        foreach ($taskToc in $taskDoc.TablesOfContents) { $taskToc.UpdatePageNumbers() }
        foreach ($taskTof in $taskDoc.TablesOfFigures) { $taskTof.UpdatePageNumbers() }
        $taskDoc.SaveAs2([IO.Path]::GetFullPath($RefreshedDocument), 16)
    }
    $taskDoc.ExportAsFixedFormat([IO.Path]::GetFullPath($OutputPdf), 17, $false)
    Write-Output ('PASS isolated_background_word_pages ' + $taskDoc.ComputeStatistics(2))
} finally {
    if ($null -ne $taskDoc) {
        $taskDoc.Close(0)
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($taskDoc)
    }
    if ($taskOwnInstance -and $null -ne $taskWord) { $taskWord.Quit(0) }
    if ($null -ne $taskWord) {
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($taskWord)
    }
}
