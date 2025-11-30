import { IconButton } from "@chakra-ui/react"
import { type QueryKey } from "@tanstack/react-query"
import { BsThreeDotsVertical } from "react-icons/bs"

import type { ItemPublic } from "@/client"
import DeleteItem from "../Items/DeleteItem"
import EditItem from "../Items/EditItem"
import { MenuContent, MenuRoot, MenuTrigger } from "../ui/menu"

interface ItemActionsMenuProps {
  item: ItemPublic
  entityName: string // ← убрано значение по умолчанию — теперь обязательно
  invalidateQueryKey?: QueryKey
}

export const ItemActionsMenu = ({
  item,
  entityName,
  invalidateQueryKey = ["items"],
}: ItemActionsMenuProps) => {
  return (
    <MenuRoot>
      <MenuTrigger asChild>
        <IconButton variant="ghost" color="inherit">
          <BsThreeDotsVertical />
        </IconButton>
      </MenuTrigger>
      <MenuContent>
        <EditItem
          item={item}
          entityName={entityName}
          invalidateQueryKey={invalidateQueryKey}
        />
        <DeleteItem
          id={item.id}
          entityName={entityName}
          invalidateQueryKey={invalidateQueryKey}
        />
      </MenuContent>
    </MenuRoot>
  )
}