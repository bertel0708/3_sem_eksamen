page 50113 "BisView Risk Orders"
{
    // Forsideboks: åbne købsordrer hos leverandører med middel eller høj risiko
    Caption = 'Ordrer hos risikoleverandører (BisView)';
    PageType = ListPart;
    SourceTable = "BisView Risk Order Buffer";
    SourceTableView = sorting(Score, "Order Date") order(descending);
    Editable = false;

    layout
    {
        area(Content)
        {
            repeater(Ordrer)
            {
                field("Order No."; Rec."Order No.")
                {
                    ApplicationArea = All;
                    ToolTip = 'Åbn købsordren.';

                    trigger OnDrillDown()
                    var
                        PurchaseHeader: Record "Purchase Header";
                    begin
                        if PurchaseHeader.Get(PurchaseHeader."Document Type"::Order, Rec."Order No.") then
                            Page.Run(Page::"Purchase Order", PurchaseHeader);
                    end;
                }
                field("Vendor Name"; Rec."Vendor Name")
                {
                    ApplicationArea = All;
                    ToolTip = 'Åbn leverandørkortet med risikomåleren.';

                    trigger OnDrillDown()
                    var
                        Vendor: Record Vendor;
                    begin
                        if Vendor.Get(Rec."Vendor No.") then
                            Page.Run(Page::"Vendor Card", Vendor);
                    end;
                }
                field(Risiko; Rec.Risiko)
                {
                    ApplicationArea = All;
                    StyleExpr = FarveStil;
                    ToolTip = 'Leverandørens risiko fra BisView: middel (gul) eller høj (rød).';
                }
                field("Order Date"; Rec."Order Date") { ApplicationArea = All; ToolTip = 'Ordredato.'; }
                field(Amount; Rec.Amount) { ApplicationArea = All; ToolTip = 'Ordrens beløb ekskl. moms.'; }
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(Opdater)
            {
                ApplicationArea = All;
                Caption = 'Opdater';
                Image = Refresh;
                ToolTip = 'Genindlæser listen.';

                trigger OnAction()
                begin
                    Indlaes();
                    CurrPage.Update(false);
                end;
            }
            action(AabnRisiko)
            {
                ApplicationArea = All;
                Caption = 'Åbn Leverandørrisiko';
                Image = Vendor;
                RunObject = page "BisView Vendor Risk List";
                ToolTip = 'Åbner oversigten over alle leverandørers risiko.';
            }
        }
    }

    var
        FarveStil: Text;

    trigger OnOpenPage()
    begin
        Indlaes();
    end;

    trigger OnAfterGetRecord()
    begin
        if Rec.Farve = 'rød' then
            FarveStil := 'Unfavorable'
        else
            FarveStil := 'Ambiguous';
    end;

    local procedure Indlaes()
    var
        Vendor: Record Vendor;
        PurchaseHeader: Record "Purchase Header";
    begin
        Rec.Reset();
        Rec.DeleteAll();
        Vendor.SetRange("BisView Status", Vendor."BisView Status"::Vurderet);
        Vendor.SetFilter("BisView Farve", '%1|%2', 'gul', 'rød');
        if Vendor.FindSet() then
            repeat
                PurchaseHeader.SetRange("Document Type", PurchaseHeader."Document Type"::Order);
                PurchaseHeader.SetRange("Buy-from Vendor No.", Vendor."No.");
                if PurchaseHeader.FindSet() then
                    repeat
                        PurchaseHeader.CalcFields(Amount);
                        Rec.Init();
                        Rec."Order No." := PurchaseHeader."No.";
                        Rec."Vendor No." := Vendor."No.";
                        Rec."Vendor Name" := Vendor.Name;
                        Rec.Score := Vendor."BisView Score";
                        Rec.Farve := Vendor."BisView Farve";
                        Rec.Risiko := Vendor."BisView Risiko";
                        Rec."Order Date" := PurchaseHeader."Order Date";
                        Rec.Amount := PurchaseHeader.Amount;
                        Rec.Insert();
                    until PurchaseHeader.Next() = 0;
            until Vendor.Next() = 0;
        Rec.SetCurrentKey(Score, "Order Date");
        Rec.Ascending(false);
        if Rec.FindFirst() then;
    end;
}
