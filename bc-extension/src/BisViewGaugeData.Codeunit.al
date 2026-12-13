codeunit 50102 "BisView Gauge Data"
{
    // Samler data til risikomåleren og håndterer knapperne i den.

    procedure Byg(var Vendor: Record Vendor): Text
    var
        Client: Codeunit "BisView Client";
        Data: JsonObject;
        Ordrer: JsonObject;
        Kontakt: JsonObject;
        Svar: JsonObject;
        Body: Text;
        Resultat: Text;
    begin
        Vendor.CalcFields("BisView Åbne ordrer", "BisView Seneste ordre");
        Data.Add('navn', Vendor.Name);
        Data.Add('status', StatusKode(Vendor."BisView Status"));
        Data.Add('score', Vendor."BisView Score");
        Data.Add('opdateret', Format(Vendor."BisView Opdateret", 0, '<Day,2>.<Month,2>.<Year4> <Hours24,2>:<Minutes,2>'));
        Data.Add('variant', HentVariant());

        Body := Client.LaesSvar(Vendor);
        if (Body <> '') and Svar.ReadFrom(Body) then
            Data.Add('svar', Svar);

        Ordrer.Add('aabne', Vendor."BisView Åbne ordrer");
        if Vendor."BisView Seneste ordre" <> 0D then
            Ordrer.Add('seneste', Format(Vendor."BisView Seneste ordre", 0, '<Day,2>.<Month,2>.<Year4>'))
        else
            Ordrer.Add('seneste', 'ingen');
        Data.Add('ordrer', Ordrer);

        Kontakt.Add('navn', Vendor.Contact);
        Kontakt.Add('tlf', Vendor."Phone No.");
        Kontakt.Add('mail', Vendor."E-Mail");
        Data.Add('kontakt', Kontakt);

        Data.WriteTo(Resultat);
        exit(Resultat);
    end;

    procedure VisOrdrer(Vendor: Record Vendor)
    var
        PurchaseHeader: Record "Purchase Header";
    begin
        PurchaseHeader.SetRange("Document Type", PurchaseHeader."Document Type"::Order);
        PurchaseHeader.SetRange("Buy-from Vendor No.", Vendor."No.");
        Page.Run(Page::"Purchase Order List", PurchaseHeader);
    end;

    // Åbner brugerens mailprogram med et færdigt udkast
    procedure Kontakt(Vendor: Record Vendor)
    var
        TypeHelper: Codeunit "Type Helper";
        Emne: Text;
        Tekst: Text;
        Nl: Text[2];
        Niveau: Text;
    begin
        if Vendor."E-Mail" = '' then begin
            Message('%1 har ingen e-mail på leverandørkortet. Kontakt: %2, telefon: %3.', Vendor.Name, Vendor.Contact, Vendor."Phone No.");
            exit;
        end;
        Nl[1] := 13;
        Nl[2] := 10;
        if Vendor."BisView Score" >= 12 then
            Niveau := 'høj'
        else
            Niveau := 'middel';

        Emne := 'Opfølgning på økonomisk situation - ' + Vendor.Name;
        Tekst := 'Hej ' + Vendor.Contact + Nl + Nl +
            'Vi gennemgår løbende vores leverandørers økonomiske situation, og jeres seneste regnskab giver en ' + Niveau + ' risikoscore hos os.' + Nl + Nl +
            'Kan vi tage en kort snak om jeres situation og leveringssikkerheden på vores åbne ordrer?' + Nl + Nl +
            'Venlig hilsen' + Nl + 'Indkøb';
        // UrlEncode laver mellemrum om til '+', som mailprogrammer viser som '+'. Derfor erstattes de med %20.
        Emne := TypeHelper.UrlEncode(Emne).Replace('+', '%20');
        Tekst := TypeHelper.UrlEncode(Tekst).Replace('+', '%20');
        Hyperlink('mailto:' + Vendor."E-Mail" + '?subject=' + Emne + '&body=' + Tekst);
    end;

    procedure HentVariant(): Text
    var
        Variant: Text;
    begin
        if IsolatedStorage.Get('BisViewVariant', DataScope::User, Variant) then
            exit(Variant);
        exit('bue');
    end;

    procedure GemVariant(Variant: Text)
    begin
        // Gemmes pr. bruger, så valget huskes næste gang et kreditorkort åbnes
        IsolatedStorage.Set('BisViewVariant', Variant, DataScope::User);
    end;

    // Fælles tekst og farve til risikokolonner (Kreditorer, Leverandørrisiko, Købsordrer)
    procedure RisikoVisning(Vendor: Record Vendor; var Tekst: Text; var Stil: Text)
    begin
        Stil := 'Standard';
        Tekst := Format(Vendor."BisView Status");
        if Vendor."BisView Status" <> Vendor."BisView Status"::Vurderet then
            exit;
        case LowerCase(Vendor."BisView Farve") of
            'grøn':
                begin
                    Stil := 'Favorable';
                    Tekst := 'Lav';
                end;
            'gul':
                begin
                    Stil := 'Ambiguous';
                    Tekst := 'Middel';
                end;
            'rød':
                begin
                    Stil := 'Unfavorable';
                    Tekst := 'Høj';
                end;
        end;
        Tekst += ' · ' + Format(Vendor."BisView Score") + '/20';
    end;

    local procedure StatusKode(Status: Enum "BisView Risk Status"): Text
    begin
        case Status of
            Status::Vurderet:
                exit('vurderet');
            Status::"Mangler CVR":
                exit('mangler_cvr');
            Status::"Ikke i datasæt":
                exit('ikke_i_datasaet');
        end;
        exit('ikke_vurderet');
    end;
}
