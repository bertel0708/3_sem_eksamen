page 50110 "BisView Vendor Risk List"
{
    Caption = 'Leverandørrisiko';
    PageType = List;
    SourceTable = Vendor;
    CardPageId = "Vendor Card";
    Editable = false;
    UsageCategory = Lists;
    ApplicationArea = All;
    AdditionalSearchTerms = 'risiko, BisView, risikoscore, leverandørrisiko, kreditorrisiko';

    layout
    {
        area(Content)
        {
            repeater(Leverandoerer)
            {
                field("No."; Rec."No.") { ApplicationArea = All; }
                field(Name; Rec.Name) { ApplicationArea = All; }
                field(Risiko; RisikoTekst)
                {
                    ApplicationArea = All;
                    Caption = 'Risiko';
                    StyleExpr = FarveStil;
                    ToolTip = 'Lav (grøn), middel (gul) eller høj (rød) risiko, eller status hvis leverandøren ikke er vurderet.';
                }
                field("BisView Score"; Rec."BisView Score")
                {
                    ApplicationArea = All;
                    StyleExpr = FarveStil;
                    BlankZero = true;
                    ToolTip = 'Risikoscore fra 0 til 20. Grøn 0-4, gul 5-11, rød 12-20.';
                }
                field("BisView Åbne ordrer"; Rec."BisView Åbne ordrer") { ApplicationArea = All; ToolTip = 'Antal åbne indkøbsordrer hos leverandøren.'; }
                field("BisView Seneste ordre"; Rec."BisView Seneste ordre") { ApplicationArea = All; ToolTip = 'Ordredato på den seneste indkøbsordre.'; }
                field(Contact; Rec.Contact) { ApplicationArea = All; }
                field("Phone No."; Rec."Phone No.") { ApplicationArea = All; }
                field("BisView Opdateret"; Rec."BisView Opdateret") { ApplicationArea = All; ToolTip = 'Hvornår scoren sidst blev hentet.'; }
            }
        }
        area(FactBoxes)
        {
            part(BisViewRisikoFB; "BisView Risk FactBox")
            {
                ApplicationArea = All;
                SubPageLink = "No." = field("No.");
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(HentValgte)
            {
                ApplicationArea = All;
                Caption = 'Hent risikoscore for valgte';
                Image = Refresh;
                ToolTip = 'Henter en ny risikoscore for de markerede leverandører.';

                trigger OnAction()
                var
                    Vendor: Record Vendor;
                    Client: Codeunit "BisView Client";
                    Antal: Integer;
                begin
                    CurrPage.SetSelectionFilter(Vendor);
                    if Vendor.FindSet(true) then
                        repeat
                            Client.OpdaterLeverandoer(Vendor);
                            Antal += 1;
                        until Vendor.Next() = 0;
                    Message('%1 leverandører er opdateret.', Antal);
                    CurrPage.Update(false);
                end;
            }
            action(VisOrdrer)
            {
                ApplicationArea = All;
                Caption = 'Vis indkøbsordrer';
                Image = Document;
                ToolTip = 'Viser åbne indkøbsordrer hos den valgte leverandør.';

                trigger OnAction()
                var
                    GaugeData: Codeunit "BisView Gauge Data";
                begin
                    GaugeData.VisOrdrer(Rec);
                end;
            }
            action(Kontakt)
            {
                ApplicationArea = All;
                Caption = 'Kontakt leverandør';
                Image = Email;
                ToolTip = 'Åbner en mail til leverandøren om deres økonomiske situation.';

                trigger OnAction()
                var
                    GaugeData: Codeunit "BisView Gauge Data";
                begin
                    GaugeData.Kontakt(Rec);
                end;
            }
        }
        area(Promoted)
        {
            group(Category_Process)
            {
                actionref(HentValgte_Promoted; HentValgte) { }
                actionref(VisOrdrer_Promoted; VisOrdrer) { }
                actionref(Kontakt_Promoted; Kontakt) { }
            }
        }
    }

    views
    {
        view(Hoej)
        {
            Caption = 'Høj risiko';
            Filters = where("BisView Farve" = const('rød'));
        }
        view(Middel)
        {
            Caption = 'Middel risiko';
            Filters = where("BisView Farve" = const('gul'));
        }
        view(IkkeVurderet)
        {
            Caption = 'Ikke vurderet';
            Filters = where("BisView Status" = filter(<> Vurderet));
        }
    }

    var
        RisikoTekst: Text;
        FarveStil: Text;

    trigger OnOpenPage()
    var
        Setup: Record "BisView Setup";
    begin
        // Højeste score først
        Rec.SetCurrentKey("BisView Score");
        Rec.Ascending(false);
        if Setup.Get() then
            if Setup."Kun demo-leverandører" then begin
                Rec.FilterGroup(10);
                Rec.SetFilter("No.", 'BV0*');
                Rec.FilterGroup(0);
            end;
    end;

    trigger OnAfterGetRecord()
    var
        Stil: Codeunit "BisView Gauge Data";
    begin
        Stil.RisikoVisning(Rec, RisikoTekst, FarveStil);
    end;
}
