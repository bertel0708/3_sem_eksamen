pageextension 50106 "BisView Purchase Order List" extends "Purchase Order List"
{
    // Viser leverandørens risiko direkte på listen over købsordrer
    layout
    {
        addafter("Buy-from Vendor Name")
        {
            field(BisViewRisiko; RisikoTekst)
            {
                ApplicationArea = All;
                Caption = 'Leverandørrisiko';
                StyleExpr = FarveStil;
                ToolTip = 'Risikoen for leverandøren på ordren: lav (grøn), middel (gul) eller høj (rød).';
            }
        }
        addfirst(factboxes)
        {
            part(BisViewRisikoFB; "BisView Risk FactBox")
            {
                ApplicationArea = All;
                SubPageLink = "No." = field("Buy-from Vendor No.");
            }
        }
    }

    var
        RisikoTekst: Text;
        FarveStil: Text;

    trigger OnAfterGetRecord()
    var
        Vendor: Record Vendor;
        Stil: Codeunit "BisView Gauge Data";
    begin
        RisikoTekst := '';
        FarveStil := 'Standard';
        if Vendor.Get(Rec."Buy-from Vendor No.") then
            Stil.RisikoVisning(Vendor, RisikoTekst, FarveStil);
    end;
}
