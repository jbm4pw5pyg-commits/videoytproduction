on run argv
    set videoName to item 1 of argv
    set coverName to item 2 of argv
    set rowIndex to (item 3 of argv) as integer
    tell application "Finder"
        repeat 15 times
            if (exists item videoName of desktop) and (exists item coverName of desktop) then exit repeat
            delay 0.3
        end repeat
        set {leftX, topY, rightX, bottomY} to bounds of window of desktop
        set occupied to {}
        repeat with obj in items of desktop
            try
                if name of obj is not in {videoName, coverName} then set end of occupied to desktop position of obj
            end try
        end repeat
        set slots to ((bottomY - topY - 112) div 118)
        if slots < 1 then return
        repeat with col from 0 to 4
            set rightPos to rightX - 92 - 274 * col
            if rightPos - 137 < (leftX + rightX) / 2 then return
            repeat with k from 0 to (slots - 1)
                set yPos to topY + 92 + ((k + rowIndex) mod slots) * 118
                set vacant to true
                repeat with pt in occupied
                    set {px, py} to contents of pt
                    if px > (rightPos - 250) and px < (rightPos + 114) and py > (yPos - 108) and py < (yPos + 108) then set vacant to false
                end repeat
                if vacant then
                    set desktop position of item videoName of desktop to {rightPos - 137, yPos}
                    set desktop position of item coverName of desktop to {rightPos, yPos}
                    return
                end if
            end repeat
        end repeat
    end tell
end run
