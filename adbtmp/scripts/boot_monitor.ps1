$log="D:\ai\deepseek\adbtmp\boot_diag.log"
$seen=@{}
$deadline=(Get-Date).AddSeconds(90)
while((Get-Date) -lt $deadline){
  $ports = Get-PnpDevice -PresentOnly -Class Ports -ErrorAction SilentlyContinue | Where-Object { $_.FriendlyName -match '\(COM\d+\)' }
  foreach($p in $ports){
    if($p.FriendlyName -match '\(COM(\d+)\)'){
      $name="COM"+$Matches[1]
      if(-not $seen.ContainsKey($name)){
        $seen[$name]=$true
        Add-Content $log "DETECT $name $($p.FriendlyName) $($p.InstanceId)"
        try{
          $sp=New-Object System.IO.Ports.SerialPort $name,115200,'None',8,'One'
          $sp.ReadTimeout=300; $sp.Open()
          $buf=New-Object byte[] 4096
          $end=(Get-Date).AddSeconds(40)
          while((Get-Date) -lt $end){
            try{ $n=$sp.Read($buf,0,4096); if($n -gt 0){ $txt=[Text.Encoding]::ASCII.GetString($buf,0,$n); Add-Content $log ("DATA["+$name+"] "+$txt) } }catch{}
          }
          $sp.Close()
        }catch{ Add-Content $log "OPENFAIL $name $($_.Exception.Message)" }
      }
    }
  }
  Start-Sleep -Milliseconds 500
}
Add-Content $log "MONITOR DONE"
