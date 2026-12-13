page 50112 "BisView Risk FactBox"
{
    Caption = 'Leverandørrisiko';
    PageType = CardPart;
    SourceTable = Vendor;
    Editable = false;

    layout
    {
        area(Content)
        {
            usercontrol(Maaler; "BisView Gauge")
            {
                ApplicationArea = All;

                trigger Ready()
                begin
                    Klar := true;
                    Tegn();
                end;

                trigger HentScore()
                var
                    Vendor: Record Vendor;
                    Client: Codeunit "BisView Client";
                begin
                    Vendor.Get(Rec."No.");
                    Client.OpdaterLeverandoer(Vendor);
                    Rec := Vendor;
                    Tegn();
                end;

                trigger VisOrdrer()
                begin
                    GaugeData.VisOrdrer(Rec);
                end;

                trigger Kontakt()
                begin
                    GaugeData.Kontakt(Rec);
                end;

                trigger VariantChanged(Variant: Text)
                begin
                    GaugeData.GemVariant(Variant);
                end;
            }
        }
    }

    var
        GaugeData: Codeunit "BisView Gauge Data";
        Klar: Boolean;

    trigger OnAfterGetCurrRecord()
    begin
        Tegn();
    end;

    local procedure Tegn()
    begin
        if not Klar then
            exit;
        if Rec."No." = '' then
            exit;
        CurrPage.Maaler.Render(GaugeData.Byg(Rec));
    end;
}
