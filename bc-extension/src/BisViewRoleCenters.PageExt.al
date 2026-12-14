// Gør "Leverandørrisiko" synlig i Indkøb-menuen på de rollecentre, der har én
pageextension 50103 "BisView Business Manager RC" extends "Business Manager Role Center"
{
    actions
    {
        addafter(Purchase_VendorList)
        {
            action(BisViewLeverandoerrisiko)
            {
                ApplicationArea = All;
                Caption = 'Leverandørrisiko';
                RunObject = page "BisView Vendor Risk List";
                ToolTip = 'Se risikoscoren for alle leverandører, med de mest risikable øverst.';
            }
        }
    }
}

pageextension 50104 "BisView Order Processor RC" extends "Order Processor Role Center"
{
    actions
    {
        addafter(Vendors)
        {
            action(BisViewLeverandoerrisiko)
            {
                ApplicationArea = All;
                Caption = 'Leverandørrisiko';
                RunObject = page "BisView Vendor Risk List";
                ToolTip = 'Se risikoscoren for alle leverandører, med de mest risikable øverst.';
            }
        }
    }
}

pageextension 50105 "BisView Purchasing Agent RC" extends "Purchasing Agent Role Center"
{
    actions
    {
        addafter(Vendors)
        {
            action(BisViewLeverandoerrisiko)
            {
                ApplicationArea = All;
                Caption = 'Leverandørrisiko';
                RunObject = page "BisView Vendor Risk List";
                ToolTip = 'Se risikoscoren for alle leverandører, med de mest risikable øverst.';
            }
        }
    }
}

pageextension 50107 "BisView AP Administrator RC" extends "Acc. Payable Administrator RC"
{
    layout
    {
        addafter(HeadlineRCAPAdministtrator)
        {
            part(BisViewRisikoOrdrer; "BisView Risk Orders")
            {
                ApplicationArea = All;
            }
        }
    }

    actions
    {
        addafter(Vendors)
        {
            action(BisViewLeverandoerrisiko)
            {
                ApplicationArea = All;
                Caption = 'Leverandørrisiko';
                RunObject = page "BisView Vendor Risk List";
                ToolTip = 'Se risikoscoren for alle leverandører, med de mest risikable øverst.';
            }
        }
    }
}
