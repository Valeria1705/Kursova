$ErrorActionPreference="Stop"
$path=(Get-ChildItem "$PSScriptRoot/../docs" -Filter '*.docx' | Where-Object Name -like '*501*').FullName
$word=New-Object -ComObject Word.Application
$word.Visible=$false
$word.DisplayAlerts=0
try{
 $doc=$word.Documents.Open($path)
 $doc.Repaginate()
 if($doc.TablesOfContents.Count -gt 0){$doc.TablesOfContents.Item(1).Update()}
 $doc.Repaginate()
 if($doc.TablesOfContents.Count -gt 0){$doc.TablesOfContents.Item(1).UpdatePageNumbers()}
 $doc.Save()
 $doc.ExportAsFixedFormat([IO.Path]::ChangeExtension($path,'.pdf'),17)
 $doc.ComputeStatistics(2)
 $doc.Close()
}finally{$word.Quit()}
