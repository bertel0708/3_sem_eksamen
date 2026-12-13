codeunit 50101 "BisView Demo Data"
{
    // Opretter 27 demo-leverandører (BV001-BV027) med kontaktinfo og indkøbsordrer,
    // så risikomåleren kan testes med rigtige data. Kan fjernes igen med FjernDemoData.

    procedure OpretDemoData()
    var
        Skabelon: Record Vendor;
        Vendor: Record Vendor;
        Client: Codeunit "BisView Client";
        Antal: Integer;
    begin
        Vendor.SetFilter("No.", 'BV0*');
        if not Vendor.IsEmpty() then
            Error('Demodata findes allerede. Fjern den først med "Fjern demodata".');

        // Bogføringsgrupper mm. kopieres fra en eksisterende leverandør i CRONUS
        Skabelon.SetFilter("Gen. Bus. Posting Group", '<>%1', '');
        Skabelon.SetFilter("Vendor Posting Group", '<>%1', '');
        Skabelon.SetFilter("No.", '<>BV0*');
        if not Skabelon.FindFirst() then
            Error('Fandt ingen eksisterende leverandør at kopiere bogføringsgrupper fra.');

        Opret('BV001', 'Kyocera Unimerco Tooling A/S', '21126543', 'Mette Lund', 1, Skabelon);
        Opret('BV002', 'Weland Danmark A/S', '67154819', 'Jonas Bech', 2, Skabelon);
        Opret('BV003', 'KH Steel ApS', '42200875', 'Sara Holm', 3, Skabelon);
        Opret('BV004', 'Carat Tools ApS', '10397677', 'Anders Krog', 4, Skabelon);
        Opret('BV005', 'Dansk Metalbearbejdning A/S', '31165989', 'Line Dahl', 5, Skabelon);
        Opret('BV006', 'Maskinfabrikken JST A/S', '31157765', 'Peter Vang', 6, Skabelon);
        Opret('BV007', 'F. Larsen Tagmaterialer A/S', '10125596', 'Mette Lund', 7, Skabelon);
        Opret('BV008', 'Søstrøm A/S', '30805321', 'Jonas Bech', 8, Skabelon);
        Opret('BV009', 'Nordisk Wavin A/S', '41895128', 'Sara Holm', 9, Skabelon);
        Opret('BV010', 'VL Staal a/s', '71148319', 'Anders Krog', 10, Skabelon);
        Opret('BV011', 'Wapro A/S', '27443745', 'Line Dahl', 11, Skabelon);
        Opret('BV012', 'Francks Køleindustri ApS', '44083523', 'Peter Vang', 12, Skabelon);
        Opret('BV013', 'Keim Scandinavia A/S', '17890042', 'Mette Lund', 13, Skabelon);
        Opret('BV014', 'Nordjysk Beslag A/S', '86779714', 'Jonas Bech', 14, Skabelon);
        Opret('BV015', 'AVN Teknik A/S', '54579128', 'Sara Holm', 15, Skabelon);
        Opret('BV016', 'Unika Danmark A/S', '78098511', 'Anders Krog', 16, Skabelon);
        Opret('BV017', 'Häfele Danmark A/S', '21287903', 'Line Dahl', 17, Skabelon);
        Opret('BV018', 'H+H Nordics A/S', '13427089', 'Peter Vang', 18, Skabelon);
        Opret('BV019', 'Unibolt A/S', '43242318', 'Mette Lund', 19, Skabelon);
        Opret('BV020', 'LiqTech Plastics A/S', '14347135', 'Jonas Bech', 20, Skabelon);
        Opret('BV021', 'Epta Refrigeration Systems ApS', '34719381', 'Sara Holm', 21, Skabelon);
        Opret('BV022', 'Fakro Danmark A/S', '35031294', 'Anders Krog', 22, Skabelon);
        Opret('BV023', 'Kaas Staalbyg A/S', '28106114', 'Line Dahl', 23, Skabelon);
        Opret('BV024', 'dan-alu a/s', '34472947', 'Peter Vang', 24, Skabelon);
        Opret('BV025', 'Novo Nordisk A/S', '24256790', 'Mette Lund', 25, Skabelon);
        Opret('BV026', 'Demo Uden CVR ApS', '', 'Jonas Bech', 26, Skabelon);
        Opret('BV027', 'P. J. Skovværktøj, Nørresundby ApS', '30827961', 'Sara Holm', 27, Skabelon);
        Commit(); // leverandører og ordrer gemmes, selv hvis API-kaldet nedenfor fejler

        // Hent score for alle undtagen BV027, som skal stå som "Ikke vurderet"
        Vendor.SetFilter("No.", 'BV001..BV026');
        if Vendor.FindSet(true) then
            repeat
                Client.OpdaterLeverandoer(Vendor);
                Antal += 1;
            until Vendor.Next() = 0;
        Message('27 demo-leverandører med indkøbsordrer er oprettet, og %1 har fået hentet risikoscore.', Antal);
    end;

    procedure FjernDemoData()
    var
        Vendor: Record Vendor;
        PurchaseHeader: Record "Purchase Header";
    begin
        PurchaseHeader.SetRange("Document Type", PurchaseHeader."Document Type"::Order);
        PurchaseHeader.SetFilter("Buy-from Vendor No.", 'BV0*');
        PurchaseHeader.DeleteAll(true);
        Vendor.SetFilter("No.", 'BV0*');
        Vendor.DeleteAll(true);
        Message('Demodata er fjernet.');
    end;

    local procedure Opret(Nr: Code[20]; Navn: Text[100]; Cvr: Text[20]; Kontakt: Text[100]; Indeks: Integer; Skabelon: Record Vendor)
    var
        Vendor: Record Vendor;
        Setup: Record "BisView Setup";
        i: Integer;
    begin
        Setup.GetSetup();
        Vendor.Init();
        Vendor."No." := Nr;
        Vendor.Insert(true);
        Vendor.Name := Navn;
        Vendor."Country/Region Code" := 'DK';
        if Cvr <> '' then
            Vendor."VAT Registration No." := 'DK' + Cvr;
        Vendor.Contact := Kontakt;
        Vendor."Phone No." := StrSubstNo('+45 55 55 %1 00', 10 + Indeks);
        if Setup."Demo e-mail" <> '' then
            Vendor."E-Mail" := Setup."Demo e-mail"
        else
            Vendor."E-Mail" := StrSubstNo('indkob.%1@example.com', LowerCase(Nr));
        Vendor."Gen. Bus. Posting Group" := Skabelon."Gen. Bus. Posting Group";
        Vendor."Vendor Posting Group" := Skabelon."Vendor Posting Group";
        Vendor."VAT Bus. Posting Group" := Skabelon."VAT Bus. Posting Group";
        Vendor."Payment Terms Code" := Skabelon."Payment Terms Code";
        Vendor."Payment Method Code" := Skabelon."Payment Method Code";
        Vendor.Modify(true);

        // 1-3 indkøbsordrer pr. leverandør med forskellige datoer
        for i := 1 to (Indeks mod 3) + 1 do
            OpretOrdre(Vendor, Today() - ((Indeks * 5 + i * 11) mod 45), Indeks + i);
    end;

    local procedure OpretOrdre(Vendor: Record Vendor; OrdreDato: Date; Seed: Integer)
    var
        PurchaseHeader: Record "Purchase Header";
        PurchaseLine: Record "Purchase Line";
        Item: Record Item;
        Linje: Integer;
    begin
        PurchaseHeader.Init();
        PurchaseHeader."Document Type" := PurchaseHeader."Document Type"::Order;
        PurchaseHeader."No." := '';
        PurchaseHeader.Insert(true);
        PurchaseHeader.Validate("Buy-from Vendor No.", Vendor."No.");
        PurchaseHeader.Validate("Order Date", OrdreDato);
        PurchaseHeader.Modify(true);

        Item.SetRange(Type, Item.Type::Inventory);
        Item.SetRange(Blocked, false);
        Item.SetFilter("Gen. Prod. Posting Group", '<>%1', '');
        Item.SetFilter("Base Unit of Measure", '<>%1', '');
        if not Item.FindSet() then
            exit;
        Item.Next(Seed mod 8);

        for Linje := 1 to (Seed mod 2) + 1 do begin
            PurchaseLine.Init();
            PurchaseLine."Document Type" := PurchaseHeader."Document Type";
            PurchaseLine."Document No." := PurchaseHeader."No.";
            PurchaseLine."Line No." := Linje * 10000;
            PurchaseLine.Insert(true);
            PurchaseLine.Validate(Type, PurchaseLine.Type::Item);
            PurchaseLine.Validate("No.", Item."No.");
            PurchaseLine.Validate(Quantity, 5 * ((Seed + Linje) mod 6 + 1));
            PurchaseLine.Modify(true);
            if Item.Next() = 0 then
                Item.FindFirst();
        end;
    end;

    // Importerer logoer fra en zip-fil. Filerne skal hedde leverandørnummeret, fx BV001.png
    procedure ImporterLogoer()
    var
        Vendor: Record Vendor;
        DataCompression: Codeunit "Data Compression";
        TempBlob: Codeunit "Temp Blob";
        FilNavn: Text;
        Indgang: Text;
        Nr: Text;
        Indgange: List of [Text];
        ZipStream: InStream;
        BilledeIn: InStream;
        BilledeOut: OutStream;
        Antal: Integer;
        Sprunget: Integer;
    begin
        if not UploadIntoStream('Vælg en zip-fil med logoer', '', 'Zip-filer (*.zip)|*.zip', FilNavn, ZipStream) then
            exit;
        DataCompression.OpenZipArchive(ZipStream, false);
        DataCompression.GetEntryList(Indgange);
        foreach Indgang in Indgange do begin
            Nr := Indgang;
            if Nr.LastIndexOf('/') > 0 then
                Nr := Nr.Substring(Nr.LastIndexOf('/') + 1);
            if Nr.LastIndexOf('.') > 1 then
                Nr := Nr.Substring(1, Nr.LastIndexOf('.') - 1);
            Nr := UpperCase(Nr);
            if (StrLen(Nr) <= 20) and (Nr <> '') and Vendor.Get(CopyStr(Nr, 1, 20)) then begin
                Clear(TempBlob);
                TempBlob.CreateOutStream(BilledeOut);
                DataCompression.ExtractEntry(Indgang, BilledeOut);
                TempBlob.CreateInStream(BilledeIn);
                Vendor.Image.ImportStream(BilledeIn, Indgang);
                Vendor.Modify();
                Antal += 1;
            end else
                if Nr <> '' then
                    Sprunget += 1;
        end;
        DataCompression.CloseZipArchive();
        Message('%1 logoer er importeret. %2 filer passede ikke til et leverandørnummer.', Antal, Sprunget);
    end;
}
