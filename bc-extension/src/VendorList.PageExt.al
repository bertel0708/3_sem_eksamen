pageextension 50101 "BisView Vendor List" extends "Vendor List"
{
    layout
    {
        addafter(Name)
        {
            field(BisViewRisiko; RisikoTekst)
            {
                ApplicationArea = All;
                Caption = 'Risiko';
                StyleExpr = FarveStil;
                ToolTip = 'Lav (grøn), middel (gul) eller høj (rød) risiko. Viser status, hvis leverandøren ikke er vurderet.';
            }
            field("BisView Score"; Rec."BisView Score")
            {
                ApplicationArea = All;
                StyleExpr = FarveStil;
                BlankZero = true;
                ToolTip = 'Risikoscore fra 0 til 20. Grøn 0-4, gul 5-11, rød 12-20.';
            }
        }
        addfirst(factboxes)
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
        addfirst(processing)
        {
            action(HentRisikoscoreValgte)
            {
                ApplicationArea = All;
                Caption = 'Hent risikoscore for valgte';
                Image = Refresh;
                Promoted = true;
                PromotedCategory = Process;
                PromotedIsBig = true;
                ToolTip = 'Henter risikoscore for de markerede leverandører.';

                trigger OnAction()
                var
                    Vendor: Record Vendor;
                    BisViewClient: Codeunit "BisView Client";
                    Antal: Integer;
                begin
                    CurrPage.SetSelectionFilter(Vendor);
                    if Vendor.FindSet(true) then
                        repeat
                            BisViewClient.OpdaterLeverandoer(Vendor);
                            Antal += 1;
                        until Vendor.Next() = 0;
                    Message('%1 leverandører er opdateret.', Antal);
                    CurrPage.Update(false);
                end;
            }
        }
    }

    views
    {
        addfirst
        {
            view(BisViewHoejRisiko)
            {
                Caption = 'Høj risiko';
                Filters = where("BisView Farve" = const('rød'));
                OrderBy = descending("BisView Score");
            }
            view(BisViewMiddelRisiko)
            {
                Caption = 'Middel risiko';
                Filters = where("BisView Farve" = const('gul'));
            }
            view(BisViewIkkeVurderet)
            {
                Caption = 'Ikke vurderet';
                Filters = where("BisView Status" = filter(<> Vurderet));
            }
        }
    }

    trigger OnOpenPage()
    var
        Setup: Record "BisView Setup";
    begin
        // Skjul CRONUS' egne leverandører, når det er slået til på BisView opsætning
        if Setup.Get() then
            if Setup."Kun demo-leverandører" then begin
                Rec.FilterGroup(10);
                Rec.SetFilter("No.", 'BV0*');
                Rec.FilterGroup(0);
            end;
    end;

    var
        FarveStil: Text;
        RisikoTekst: Text;

    trigger OnAfterGetRecord()
    begin
        FarveStil := 'Standard';
        RisikoTekst := Format(Rec."BisView Status");
        if Rec."BisView Status" = Rec."BisView Status"::Vurderet then
            case LowerCase(Rec."BisView Farve") of
                'grøn':
                    begin
                        FarveStil := 'Favorable';
                        RisikoTekst := 'Lav';
                    end;
                'gul':
                    begin
                        FarveStil := 'Ambiguous';
                        RisikoTekst := 'Middel';
                    end;
                'rød':
                    begin
                        FarveStil := 'Unfavorable';
                        RisikoTekst := 'Høj';
                    end;
            end;
    end;
}
