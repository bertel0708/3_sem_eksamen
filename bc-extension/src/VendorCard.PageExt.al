pageextension 50100 "BisView Vendor Card" extends "Vendor Card"
{
    layout
    {
        // Kreditorstatistik flyttes fra højre side ind nederst på selve kortet (som sidste oversigtspanel)
        modify(VendorStatisticsFactBox)
        {
            Visible = false;
        }
        addlast(Content)
        {
            part(BisViewStatistik; "Vendor Statistics FactBox")
            {
                ApplicationArea = All;
                Caption = 'Kreditorstatistik';
                SubPageLink = "No." = field("No."),
                              "Currency Filter" = field("Currency Filter"),
                              "Date Filter" = field("Date Filter"),
                              "Global Dimension 1 Filter" = field("Global Dimension 1 Filter"),
                              "Global Dimension 2 Filter" = field("Global Dimension 2 Filter");
            }
        }
        // Risikomåleren lige under leverandørens logo
        addafter(Control82)
        {
            part(BisViewRisiko; "BisView Risk FactBox")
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
            action(HentRisikoscore)
            {
                ApplicationArea = All;
                Caption = 'Hent risikoscore';
                Image = Refresh;
                Promoted = true;
                PromotedCategory = Process;
                PromotedIsBig = true;
                ToolTip = 'Henter en ny risikoscore fra BisView ud fra leverandørens CVR-nummer.';

                trigger OnAction()
                var
                    BisViewClient: Codeunit "BisView Client";
                begin
                    BisViewClient.OpdaterLeverandoer(Rec);
                    CurrPage.Update(false);
                end;
            }
            action(BisViewVisOrdrer)
            {
                ApplicationArea = All;
                Caption = 'Vis indkøbsordrer';
                Image = Document;
                Promoted = true;
                PromotedCategory = Process;
                ToolTip = 'Viser åbne indkøbsordrer hos denne leverandør.';

                trigger OnAction()
                var
                    GaugeData: Codeunit "BisView Gauge Data";
                begin
                    GaugeData.VisOrdrer(Rec);
                end;
            }
            action(BisViewKontakt)
            {
                ApplicationArea = All;
                Caption = 'Kontakt leverandør';
                Image = Email;
                Promoted = true;
                PromotedCategory = Process;
                ToolTip = 'Åbner en mail til leverandøren om deres økonomiske situation.';

                trigger OnAction()
                var
                    GaugeData: Codeunit "BisView Gauge Data";
                begin
                    GaugeData.Kontakt(Rec);
                end;
            }
        }
    }
}
