on run argv
    set hoursBack to 48
    if (count of argv) > 0 then
        try
            set hoursBack to (item 1 of argv) as integer
        end try
    end if

    set cutoffDate to (current date)
    set cutoffDate to cutoffDate - (hoursBack * 60 * 60)

    set scannedCount to 0
    set matchedCount to 0
    set outputLines to {}
    set generatedAt to do shell script "date +%Y-%m-%dT%H:%M:%S%z"

    tell application "Microsoft Outlook"
        if not running then
            launch
            delay 1
        end if

        try
            set inboxMessages to messages of inbox
        on error errMsg number errNum
            error "Unable to access Outlook inbox: " & errMsg & " (" & errNum & ")"
        end try

        repeat with m in inboxMessages
            set scannedCount to scannedCount + 1
            try
                set recvDate to time received of m
                if recvDate is greater than or equal to cutoffDate then
                    set matchedCount to matchedCount + 1

                    set subjectText to ""
                    set senderText to ""
                    set senderEmailText to ""
                    set unreadText to "false"
                    set flaggedText to "false"
                    set importanceText to "normal"

                    try
                        set subjectText to subject of m
                    end try

                    try
                        set senderText to sender of m as string
                    end try

                    try
                        set senderEmailText to sender email address of m
                    end try

                    try
                        if (read status of m) is false then set unreadText to "true"
                    end try

                    try
                        set flagState to flagged status of m
                        if flagState is not 0 then set flaggedText to "true"
                    end try

                    try
                        set importanceText to (importance of m) as string
                    end try

                    set lineOut to my sanitize_field(subjectText) & tab & my sanitize_field(senderText) & tab & my sanitize_field(senderEmailText) & tab & my sanitize_field(recvDate as string) & tab & unreadText & tab & flaggedText & tab & my sanitize_field(importanceText)
                    set end of outputLines to lineOut
                end if
            end try
        end repeat
    end tell

    set metaLine to "#META" & tab & "generatedAt=" & generatedAt & tab & "windowHours=" & (hoursBack as string) & tab & "scannedCount=" & (scannedCount as string) & tab & "matchedCount=" & (matchedCount as string)

    if (count of outputLines) is 0 then
        return metaLine
    end if

    set AppleScript's text item delimiters to linefeed
    set bodyText to outputLines as string
    set AppleScript's text item delimiters to ""

    return metaLine & linefeed & bodyText
end run

on sanitize_field(v)
    if v is missing value then return ""
    set s to v as string

    set AppleScript's text item delimiters to tab
    set parts to every text item of s
    set AppleScript's text item delimiters to " "
    set s to parts as string

    set AppleScript's text item delimiters to return
    set parts to every text item of s
    set AppleScript's text item delimiters to " "
    set s to parts as string

    set AppleScript's text item delimiters to linefeed
    set parts to every text item of s
    set AppleScript's text item delimiters to " "
    set s to parts as string

    set AppleScript's text item delimiters to ""
    return s
end sanitize_field
