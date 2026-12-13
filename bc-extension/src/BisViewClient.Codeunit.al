codeunit 50100 "BisView Client"
{
    // Kalder BisView API'et: GET {API URL}/api/suppliers/{cvr}/risk-score
    // med headeren X-API-Key. Svaret gemmes på leverandøren, så måleren kan vise forklaringen.

    // Henter og gemmer scoren. Manglende CVR og "ikke i datasæt" giver en status i stedet for en fejl.
    procedure OpdaterLeverandoer(var Vendor: Record Vendor)
    var
        Cvr: Text;
        Body: Text;
    begin
        Cvr := FindCvr(Vendor);
        if Cvr = '' then begin
            SaetStatus(Vendor, "BisView Risk Status"::"Mangler CVR");
            exit;
        end;

        if HentSvar(Cvr, Body) = 404 then begin
            SaetStatus(Vendor, "BisView Risk Status"::"Ikke i datasæt");
            exit;
        end;

        GemSvar(Vendor, Body);
    end;

    // Bruges af "Test forbindelse" på opsætningssiden
    procedure HentScore(Cvr: Text; var Score: Integer; var Farve: Text)
    var
        Body: Text;
        Json: JsonObject;
        Token: JsonToken;
    begin
        if HentSvar(Cvr, Body) = 404 then
            Error('Virksomheden med CVR %1 findes ikke i BisViews datasæt.', Cvr);
        Json.ReadFrom(Body);
        Json.Get('score', Token);
        Score := Token.AsValue().AsInteger();
        Json.Get('farve', Token);
        Farve := Token.AsValue().AsText();
    end;

    // Returnerer HTTP-statuskoden (200 eller 404). Andre fejl stopper med en forklaring.
    procedure HentSvar(Cvr: Text; var Body: Text): Integer
    var
        Setup: Record "BisView Setup";
        Client: HttpClient;
        Response: HttpResponseMessage;
        Json: JsonObject;
        Url: Text;
        ApiKey: Text;
    begin
        Setup.GetSetup();
        if Setup."API URL" = '' then
            Error('Udfyld API-adressen på siden BisView opsætning.');
        ApiKey := Setup.GetApiKey();
        if ApiKey = '' then
            Error('Udfyld API-nøglen på siden BisView opsætning.');

        Url := Setup."API URL".Trim().TrimEnd('/');
        if not (Url.StartsWith('https://') or Url.StartsWith('http://')) then
            Url := 'https://' + Url; // adressen skal have https:// foran
        Url += '/api/suppliers/' + Cvr + '/risk-score';

        Client.Timeout := 60000; // første kald kan være langsomt, hvis API'et lige er startet
        Client.DefaultRequestHeaders.Add('X-API-Key', ApiKey);

        if not Client.Get(Url, Response) then
            Error('Kunne ikke kontakte BisView API''et på %1. Tjek adressen, og at udgående kald er tilladt for extensionen (Tillad HttpClient-anmodninger). Teknisk fejl: %2', Url, GetLastErrorText());

        if not Response.IsSuccessStatusCode() then
            case Response.HttpStatusCode() of
                404:
                    exit(404);
                400:
                    Error('CVR-nummeret %1 er ugyldigt. Det skal være 8 cifre.', Cvr);
                401:
                    Error('API''et afviste nøglen. Tjek API-nøglen på siden BisView opsætning.');
                else
                    Error('BisView API''et svarede med fejl %1.', Response.HttpStatusCode());
            end;

        Response.Content().ReadAs(Body);
        if not Json.ReadFrom(Body) then
            Error('Svaret fra API''et kunne ikke læses som JSON. Adresse: %1. Svarets start: %2', Url, CopyStr(Body, 1, 300));
        exit(Response.HttpStatusCode());
    end;

    local procedure GemSvar(var Vendor: Record Vendor; Body: Text)
    var
        Json: JsonObject;
        Token: JsonToken;
        OutStr: OutStream;
    begin
        Json.ReadFrom(Body);
        Json.Get('score', Token);
        Vendor."BisView Score" := Token.AsValue().AsInteger();
        Json.Get('farve', Token);
        Vendor."BisView Farve" := CopyStr(Token.AsValue().AsText(), 1, MaxStrLen(Vendor."BisView Farve"));

        Vendor."BisView Begrundelse" := '';
        if Json.Get('begrundelse', Token) then
            Vendor."BisView Begrundelse" := CopyStr(Token.AsValue().AsText(), 1, MaxStrLen(Vendor."BisView Begrundelse"))
        else
            if Json.Get('point', Token) then
                Vendor."BisView Begrundelse" := CopyStr(LavBegrundelse(Token.AsObject()), 1, MaxStrLen(Vendor."BisView Begrundelse"));

        Vendor."BisView Svar".CreateOutStream(OutStr, TextEncoding::UTF8);
        OutStr.WriteText(Body);
        Vendor."BisView Status" := "BisView Risk Status"::Vurderet;
        Vendor."BisView Risiko" := CopyStr(RisikoTekst(Vendor."BisView Score") + ' · ' + Format(Vendor."BisView Score") + '/20', 1, MaxStrLen(Vendor."BisView Risiko"));
        Vendor."BisView Opdateret" := CurrentDateTime();
        Vendor.Modify();
    end;

    local procedure SaetStatus(var Vendor: Record Vendor; Status: Enum "BisView Risk Status")
    begin
        Vendor."BisView Status" := Status;
        Vendor."BisView Risiko" := CopyStr(Format(Status), 1, MaxStrLen(Vendor."BisView Risiko"));
        Vendor."BisView Score" := 0;
        Vendor."BisView Farve" := '';
        Vendor."BisView Begrundelse" := '';
        Clear(Vendor."BisView Svar");
        Vendor."BisView Opdateret" := CurrentDateTime();
        Vendor.Modify();
    end;

    local procedure RisikoTekst(Score: Integer): Text
    begin
        if Score <= 4 then
            exit('Lav risiko');
        if Score <= 11 then
            exit('Middel risiko');
        exit('Høj risiko');
    end;

    procedure LaesSvar(var Vendor: Record Vendor): Text
    var
        InStr: InStream;
        Body: Text;
    begin
        Vendor.CalcFields("BisView Svar");
        if not Vendor."BisView Svar".HasValue() then
            exit('');
        Vendor."BisView Svar".CreateInStream(InStr, TextEncoding::UTF8);
        InStr.ReadText(Body);
        exit(Body);
    end;

    local procedure LavBegrundelse(Point: JsonObject): Text
    var
        Faktor: Text;
        Token: JsonToken;
        Resultat: Text;
        Antal: Integer;
    begin
        // Kort tekst til listevisning, fx "likviditet: 4, soliditet: 1"
        foreach Faktor in Point.Keys() do begin
            Point.Get(Faktor, Token);
            Antal := Token.AsValue().AsInteger();
            if Antal > 0 then begin
                if Resultat <> '' then
                    Resultat += ', ';
                Resultat += Faktor + ': ' + Format(Antal);
            end;
        end;
        if Resultat = '' then
            exit('Ingen risikopoint');
        exit('Point fra ' + Resultat);
    end;

    // CVR tages fra Momsregistreringsnr., fx "DK12345678". Tom tekst, hvis der ikke er 8 cifre.
    procedure FindCvr(Vendor: Record Vendor): Text
    var
        Kilde: Text;
        Cifre: Text;
    begin
        Kilde := Vendor."VAT Registration No.";
        Cifre := DelChr(Kilde, '=', DelChr(Kilde, '=', '0123456789'));
        if StrLen(Cifre) < 8 then
            exit('');
        exit(CopyStr(Cifre, StrLen(Cifre) - 7, 8));
    end;
}
